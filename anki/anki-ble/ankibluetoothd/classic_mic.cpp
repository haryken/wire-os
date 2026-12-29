// Headset microphone support over HFP.
//
// The HFP profile is only started once the user turns on "mic" in
// bluetooth_speakers.json. vic-cloud opens /tmp/wire-bt-mic.sock for one listen.
// The daemon pauses A2DP, opens SCO, and answers with the SCO sample rate.
// Closing that socket closes SCO and lets A2DP resume.
#include "classic_speaker.h"

#include "btstack.h"
#include "btutils.h"
#include "log.h"

#include <hardware/bt_hf.h>
#include <hardware/bt_hf_vendor.h>

#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/un.h>
#include <unistd.h>

#include <atomic>
#include <cctype>
#include <chrono>
#include <mutex>
#include <string>
#include <thread>

namespace Anki {
namespace BluetoothStack {
namespace {

const char* kStorePath = "/data/data/com.anki.victor/persistent/wireos/bluetooth_speakers.json";
const char* kBtConfigPath = "/data/misc/bluetooth/bt_config.conf";
const char* kMicSockPath = "/tmp/wire-bt-mic.sock";
const char* kMicReadyPath = "/tmp/wire-bt-mic-ready";

const int kAtErrNotSupported = 4;
const int kConnectTimeoutMs = 15000;
const int kScoTimeoutMs = 3000;
const int kMaxConnectTries = 2;

using Clock = std::chrono::steady_clock;

std::mutex sMutex;
const bthf_interface_t* sHf = nullptr;
const bthf_vendor_interface_t* sHfVendor = nullptr;
bthf_connection_state_t sConn = BTHF_CONNECTION_STATE_DISCONNECTED;
bthf_audio_state_t sAudio = BTHF_AUDIO_STATE_DISCONNECTED;
std::string sHfAddr;
bool sWideband = false;
int sConnEvents = 0;

std::atomic<bool> sStarted(false);
std::atomic<bool> sStop(false);
std::atomic<bool> sMicActive(false);
std::atomic<bool> sA2dpIdle(true);

std::string ReadFile(const char* path) {
  std::string out;
  FILE* file = fopen(path, "r");
  if (!file) {
    return out;
  }
  char buf[1024];
  size_t n;
  while ((n = fread(buf, 1, sizeof(buf), file)) > 0 && out.size() < 65536) {
    out.append(buf, n);
  }
  fclose(file);
  return out;
}

bool MicSettingOn() {
  std::string text = ReadFile(kStorePath);
  size_t key = text.find("\"mic\"");
  if (key == std::string::npos) {
    return false;
  }
  size_t pos = text.find(':', key);
  if (pos == std::string::npos) {
    return false;
  }
  pos++;
  while (pos < text.size() && std::isspace(static_cast<unsigned char>(text[pos]))) {
    pos++;
  }
  return text.compare(pos, 4, "true") == 0;
}

// False only when the device's service list is known and has no headset profile.
bool MayHaveMic(const std::string& address) {
  std::string text = ReadFile(kBtConfigPath);
  for (char& c : text) {
    c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
  }
  size_t start = text.find("[" + address + "]");
  if (start == std::string::npos) {
    return true;
  }
  size_t end = text.find("\n[", start + 1);
  std::string section = text.substr(start, end == std::string::npos ? std::string::npos : end - start);
  size_t svc = section.find("\nservice");
  if (svc == std::string::npos) {
    return true;
  }
  size_t eol = section.find('\n', svc + 1);
  std::string line = section.substr(svc, eol == std::string::npos ? std::string::npos : eol - svc);
  return line.find("0000111e-") != std::string::npos || line.find("00001108-") != std::string::npos;
}

void WriteReady(bool ready) {
  FILE* file = fopen(kMicReadyPath, "w");
  if (!file) {
    return;
  }
  fputs(ready ? "1\n" : "0\n", file);
  fclose(file);
  chmod(kMicReadyPath, 0666);
}

std::string AddrOf(const bt_bdaddr_t* addr) {
  return addr ? bt_bdaddr_t_to_string(addr) : std::string();
}

bt_bdaddr_t Bda(const std::string& address) {
  bt_bdaddr_t bda;
  memset(&bda, 0, sizeof(bda));
  bt_bdaddr_t_from_string(address, &bda);
  return bda;
}

std::string SpeakerAddress() {
  BluetoothDaemon::OnClassicStatusArgs status = ClassicStatus();
  return status.connected ? std::string(status.address) : std::string();
}

void ReplyOk(bt_bdaddr_t* addr) {
  if (sHf && addr) {
    sHf->at_response(BTHF_AT_RESPONSE_OK, 0, addr);
  }
}

void ReplyError(bt_bdaddr_t* addr) {
  if (sHf && addr) {
    sHf->at_response(BTHF_AT_RESPONSE_ERROR, kAtErrNotSupported, addr);
  }
}

void HfConnectionCb(bthf_connection_state_t state, bt_bdaddr_t* addr) {
  std::string address = AddrOf(addr);
  logi("classic hfp state %d %s", static_cast<int>(state), address.c_str());
  std::lock_guard<std::mutex> lock(sMutex);
  sConn = state;
  sConnEvents++;
  if (state == BTHF_CONNECTION_STATE_DISCONNECTED) {
    sHfAddr.clear();
    sAudio = BTHF_AUDIO_STATE_DISCONNECTED;
    sWideband = false;
  } else {
    sHfAddr = address;
  }
}

void HfAudioCb(bthf_audio_state_t state, bt_bdaddr_t* addr) {
  logi("classic sco state %d %s", static_cast<int>(state), AddrOf(addr).c_str());
  std::lock_guard<std::mutex> lock(sMutex);
  sAudio = state;
}

void HfVrCb(bthf_vr_state_t, bt_bdaddr_t* addr) { ReplyError(addr); }
void HfNoopCb(bt_bdaddr_t*) {}
void HfVolumeCb(bthf_volume_type_t, int, bt_bdaddr_t*) {}
void HfDialCb(char*, bt_bdaddr_t* addr) { ReplyError(addr); }
void HfDtmfCb(char, bt_bdaddr_t*) {}
void HfNrecCb(bthf_nrec_t, bt_bdaddr_t*) {}
void HfChldCb(bthf_chld_type_t, bt_bdaddr_t* addr) { ReplyError(addr); }
void HfUnknownCb(char*, bt_bdaddr_t* addr) { ReplyError(addr); }

void HfWbsCb(bthf_wbs_config_t wbs, bt_bdaddr_t*) {
  logi("classic hfp wbs %d", static_cast<int>(wbs));
  std::lock_guard<std::mutex> lock(sMutex);
  sWideband = wbs == BTHF_WBS_YES;
}

void HfCindCb(bt_bdaddr_t* addr) {
  if (sHf && addr) {
    sHf->cind_response(1, 0, 0, BTHF_CALL_STATE_IDLE, 5, 0, 5, addr);
  }
}

void HfCopsCb(bt_bdaddr_t* addr) {
  if (sHf && addr) {
    sHf->cops_response("", addr);
  }
}

void HfClccCb(bt_bdaddr_t* addr) {
  if (sHf && addr) {
    sHf->clcc_response(0, BTHF_CALL_DIRECTION_OUTGOING, BTHF_CALL_STATE_IDLE, BTHF_CALL_TYPE_VOICE,
                       BTHF_CALL_MPTY_TYPE_SINGLE, "", BTHF_CALL_ADDRTYPE_UNKNOWN, addr);
  }
}

void HfBindCb(char*, bthf_vendor_bind_type_t type, bt_bdaddr_t* addr) {
  if (!sHfVendor || !addr) {
    return;
  }
  if (type == BTHF_VENDOR_BIND_TEST) {
    sHfVendor->bind_string_response_vendor("(2)", addr);
    ReplyOk(addr);
  } else if (type == BTHF_VENDOR_BIND_READ) {
    sHfVendor->bind_response_vendor(2, BTHF_VENDOR_HF_INDICATOR_STATE_ENABLED, addr);
    ReplyOk(addr);
  }
}

void HfBievCb(char*, bt_bdaddr_t* addr) { ReplyOk(addr); }

bthf_callbacks_t sHfCallbacks = {
    sizeof(bthf_callbacks_t),
    HfConnectionCb,
    HfAudioCb,
    HfVrCb,
    HfNoopCb,
    HfNoopCb,
    HfVolumeCb,
    HfDialCb,
    HfDtmfCb,
    HfNrecCb,
    HfWbsCb,
    HfChldCb,
    ReplyOk,
    HfCindCb,
    HfCopsCb,
    HfClccCb,
    HfUnknownCb,
    HfNoopCb,
    nullptr,
    nullptr,
};

bthf_vendor_callbacks_t sHfVendorCallbacks = {
    sizeof(bthf_vendor_callbacks_t),
    HfBindCb,
    HfBievCb,
};

bool InitHfp() {
  const bt_interface_t* iface = GetBtInterface();
  if (!iface) {
    return false;
  }
  const bthf_interface_t* hf =
      static_cast<const bthf_interface_t*>(iface->get_profile_interface(BT_PROFILE_HANDSFREE_ID));
  if (!hf || !hf->init) {
    loge("classic hfp profile missing");
    return false;
  }
  const bthf_vendor_interface_t* vendor = static_cast<const bthf_vendor_interface_t*>(
      iface->get_profile_interface(BT_PROFILE_HANDSFREE_VENDOR_ID));
  if (vendor && vendor->init_vendor && vendor->init_vendor(&sHfVendorCallbacks) == BT_STATUS_SUCCESS) {
    sHfVendor = vendor;
  }
  sHf = hf;
  bt_status_t status = hf->init(&sHfCallbacks, 1);
  if (status != BT_STATUS_SUCCESS) {
    loge("classic hfp init failed: %s", bt_status_t_to_string(status).c_str());
    sHf = nullptr;
    return false;
  }
  logi("classic hfp ready");
  // Registration finishes asynchronously.
  std::this_thread::sleep_for(std::chrono::seconds(1));
  return true;
}

bthf_connection_state_t ConnState(std::string* addr) {
  std::lock_guard<std::mutex> lock(sMutex);
  if (addr) {
    *addr = sHfAddr;
  }
  return sConn;
}

int ConnEvents() {
  std::lock_guard<std::mutex> lock(sMutex);
  return sConnEvents;
}

bthf_audio_state_t AudioState() {
  std::lock_guard<std::mutex> lock(sMutex);
  return sAudio;
}

void SleepMs(int ms) {
  std::this_thread::sleep_for(std::chrono::milliseconds(ms));
}

long SinceMs(Clock::time_point t) {
  return static_cast<long>(std::chrono::duration_cast<std::chrono::milliseconds>(Clock::now() - t).count());
}

// True while the client still holds its end of the socket.
bool ClientAlive(int fd, int wait_ms) {
  pollfd pfd;
  pfd.fd = fd;
  pfd.events = POLLIN;
  pfd.revents = 0;
  int ready = poll(&pfd, 1, wait_ms);
  if (ready < 0) {
    return errno == EINTR;
  }
  if (ready == 0) {
    return true;
  }
  char c;
  ssize_t n = recv(fd, &c, 1, MSG_DONTWAIT);
  return n > 0 || (n < 0 && (errno == EAGAIN || errno == EINTR));
}

void SendLine(int fd, const char* line) {
  (void) send(fd, line, strlen(line), MSG_NOSIGNAL | MSG_DONTWAIT);
}

void CloseSco(const std::string& address) {
  bt_bdaddr_t bda = Bda(address);
  if (AudioState() != BTHF_AUDIO_STATE_DISCONNECTED) {
    sHf->disconnect_audio(&bda);
    Clock::time_point t = Clock::now();
    while (AudioState() != BTHF_AUDIO_STATE_DISCONNECTED && SinceMs(t) < 1500) {
      SleepMs(20);
    }
  }
}

void ServeClient(int fd, const std::string& address) {
  bt_bdaddr_t bda = Bda(address);
  sMicActive = true;
  Clock::time_point t = Clock::now();
  while (!sA2dpIdle && SinceMs(t) < 1500) {
    SleepMs(10);
  }
  bool up = false;
  if (sHf->connect_audio(&bda) == BT_STATUS_SUCCESS) {
    t = Clock::now();
    bool opening = false;
    while (SinceMs(t) < kScoTimeoutMs && ClientAlive(fd, 0)) {
      bthf_audio_state_t state = AudioState();
      if (state == BTHF_AUDIO_STATE_CONNECTED) {
        up = true;
        break;
      }
      if (state == BTHF_AUDIO_STATE_CONNECTING) {
        opening = true;
      } else if (opening) {
        break;
      }
      SleepMs(20);
    }
  }
  if (up) {
    bool wideband;
    {
      std::lock_guard<std::mutex> lock(sMutex);
      wideband = sWideband;
    }
    SendLine(fd, wideband ? "16000\n" : "8000\n");
    while (!sStop && AudioState() == BTHF_AUDIO_STATE_CONNECTED && ClientAlive(fd, 100)) {
    }
  } else {
    loge("classic sco open failed");
    SendLine(fd, "0\n");
    if (AudioState() == BTHF_AUDIO_STATE_DISCONNECTED) {
      sHf->disconnect_audio(&bda);
    }
  }
  CloseSco(address);
  sMicActive = false;
}

int ListenMic() {
  unlink(kMicSockPath);
  int fd = socket(AF_UNIX, SOCK_STREAM | SOCK_NONBLOCK | SOCK_CLOEXEC, 0);
  if (fd < 0) {
    return -1;
  }
  sockaddr_un addr;
  memset(&addr, 0, sizeof(addr));
  addr.sun_family = AF_UNIX;
  strncpy(addr.sun_path, kMicSockPath, sizeof(addr.sun_path) - 1);
  if (bind(fd, reinterpret_cast<sockaddr*>(&addr), sizeof(addr)) < 0 || listen(fd, 2) < 0) {
    close(fd);
    return -1;
  }
  chmod(kMicSockPath, 0666);
  return fd;
}

void MicThread() {
  WriteReady(false);
  int server = ListenMic();
  if (server < 0) {
    loge("classic mic socket failed: %s", strerror(errno));
    return;
  }
  bool enabled = false;
  bool init_failed = false;
  bool ready = false;
  std::string target;
  bool candidate = false;
  int tries = 0;
  Clock::time_point next_setting = Clock::now();
  Clock::time_point next_try = Clock::now();
  Clock::time_point attempt = Clock::now();
  bool attempting = false;
  int attempt_events = 0;
  std::string closing;

  while (!sStop) {
    Clock::time_point now = Clock::now();
    if (now >= next_setting) {
      enabled = MicSettingOn();
      next_setting = now + std::chrono::seconds(1);
    }
    if (enabled && !sHf && !init_failed && !InitHfp()) {
      init_failed = true;
    }

    std::string speaker = enabled ? SpeakerAddress() : std::string();
    if (speaker != target) {
      target = speaker;
      candidate = !target.empty() && MayHaveMic(target);
      tries = 0;
      attempting = false;
      // Give the headset a moment to open HFP itself.
      next_try = now + std::chrono::milliseconds(1500);
      if (!target.empty() && !candidate) {
        logi("classic mic: %s has no headset profile", target.c_str());
      }
    }

    std::string hf_addr;
    bthf_connection_state_t conn = ConnState(&hf_addr);
    if (sHf) {
      if (attempting && (ConnEvents() != attempt_events || SinceMs(attempt) > kConnectTimeoutMs)) {
        attempting = false;
        next_try = now + std::chrono::seconds(3);
      }
      if (conn == BTHF_CONNECTION_STATE_DISCONNECTED) {
        closing.clear();
        if (candidate && !attempting && tries < kMaxConnectTries && now >= next_try) {
          bt_bdaddr_t bda = Bda(target);
          tries++;
          attempting = true;
          attempt = now;
          attempt_events = ConnEvents();
          logi("classic hfp connect %s (try %d)", target.c_str(), tries);
          sHf->connect(&bda);
        }
      } else if (hf_addr != target) {
        if (closing != hf_addr) {
          closing = hf_addr;
          bt_bdaddr_t bda = Bda(hf_addr);
          sHf->disconnect(&bda);
        }
      } else if (conn == BTHF_CONNECTION_STATE_SLC_CONNECTED) {
        tries = 0;
      }
      // A SCO link nobody asked for would keep the headset in call mode.
      if (AudioState() == BTHF_AUDIO_STATE_CONNECTED && !hf_addr.empty()) {
        CloseSco(hf_addr);
      }
    }

    bool now_ready = !target.empty() && conn == BTHF_CONNECTION_STATE_SLC_CONNECTED && hf_addr == target;
    if (now_ready != ready) {
      ready = now_ready;
      WriteReady(ready);
    }

    pollfd pfd;
    pfd.fd = server;
    pfd.events = POLLIN;
    pfd.revents = 0;
    if (poll(&pfd, 1, 200) > 0) {
      int client = accept4(server, nullptr, nullptr, SOCK_CLOEXEC);
      if (client >= 0) {
        if (ready) {
          ServeClient(client, target);
        } else {
          SendLine(client, "0\n");
        }
        close(client);
      }
    }
  }
  WriteReady(false);
  close(server);
}

}  // namespace

void ClassicMicStart() {
  if (sStarted.exchange(true)) {
    return;
  }
  std::thread(MicThread).detach();
}

void ClassicMicStop() {
  sStop = true;
}

bool ClassicMicActive() {
  return sMicActive;
}

void ClassicMicSetA2dpIdle(bool idle) {
  sA2dpIdle = idle;
}

}  // namespace BluetoothStack
}  // namespace Anki
