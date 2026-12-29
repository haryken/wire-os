#include "classic_speaker.h"
#include "log.h"

#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/select.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/time.h>
#include <sys/un.h>
#include <time.h>
#include <unistd.h>

#include <atomic>
#include <thread>
#include <vector>

namespace Anki {
namespace BluetoothStack {
namespace {

const char* kPcmPath = "/tmp/wire-bt-pcm.sock";
const char* kRoutePath = "/tmp/wire-bt-route";
const char* kCtrlPath = "/data/misc/bluetooth/.a2dp_ctrl";
const char* kDataPath = "/data/misc/bluetooth/.a2dp_data";
const uint32_t kPcmMagic = 0x4d435057;
const int kOutRate = 44100;
const uint8_t kCmdCheckReady = 1;
const uint8_t kCmdStart = 3;
const uint8_t kCmdStop = 4;
const uint8_t kAckSuccess = 0;
const uint32_t kA2dpCodecPcm = 0x40;
// Robot SBC reader consumes 512-byte PCM frames. A packet that ends mid-frame
// makes that reader repeat the leftover bytes and never fetch the next packet.
const size_t kA2dpPcmAlign = 512;
const size_t kMixFrames = 512;
const size_t kQueueLimitFrames = 44100 * 80 / 1000;
const int kSockBufBytes = 8192;
const size_t kMaxClients = 4;
const int kA2dpWriteTimeoutMs = 1000;
const int kA2dpCtrlTimeoutSec = 3;
const uint64_t kMaxCatchUpFrames = kOutRate / 10;

std::atomic<bool> sAudioStarted(false);

struct PcmHeader {
  uint32_t magic;
  uint32_t rate;
  uint16_t channels;
  uint16_t bits;
};

struct Client {
  int fd = -1;
  bool ready = false;
  PcmHeader header {};
  double phase = 0;
  std::vector<uint8_t> incoming;
  std::vector<int16_t> queued;
};

void WriteRoute(bool on) {
  FILE* file = fopen(kRoutePath, "w");
  if (!file) {
    return;
  }
  fputs(on ? "1\n" : "0\n", file);
  fclose(file);
  chmod(kRoutePath, 0666);
}

void SetNonblock(int fd) {
  int flags = fcntl(fd, F_GETFL, 0);
  if (flags >= 0) {
    fcntl(fd, F_SETFL, flags | O_NONBLOCK);
  }
}

void ShrinkSocket(int fd) {
  int size = kSockBufBytes;
  setsockopt(fd, SOL_SOCKET, SO_SNDBUF, &size, sizeof(size));
  setsockopt(fd, SOL_SOCKET, SO_RCVBUF, &size, sizeof(size));
}

int ConnectUnix(const char* path) {
  int fd = socket(AF_UNIX, SOCK_STREAM, 0);
  if (fd < 0) {
    return -1;
  }
  sockaddr_un addr;
  memset(&addr, 0, sizeof(addr));
  addr.sun_family = AF_UNIX;
  strncpy(addr.sun_path, path, sizeof(addr.sun_path) - 1);
  if (connect(fd, reinterpret_cast<sockaddr*>(&addr), sizeof(addr)) < 0) {
    close(fd);
    return -1;
  }
  ShrinkSocket(fd);
  return fd;
}

bool ReadFull(int fd, void* buf, size_t len) {
  uint8_t* out = static_cast<uint8_t*>(buf);
  size_t got = 0;
  while (got < len) {
    ssize_t n = read(fd, out + got, len - got);
    if (n < 0 && errno == EINTR) {
      continue;
    }
    if (n <= 0) {
      return false;
    }
    got += static_cast<size_t>(n);
  }
  return true;
}

bool WriteFull(int fd, const void* buf, size_t len) {
  const uint8_t* in = static_cast<const uint8_t*>(buf);
  size_t sent = 0;
  while (sent < len) {
    ssize_t n = send(fd, in + sent, len - sent, MSG_NOSIGNAL);
    if (n < 0 && errno == EINTR) {
      continue;
    }
    if (n <= 0) {
      return false;
    }
    sent += static_cast<size_t>(n);
  }
  return true;
}

// The stack's reader gives up on a packet after 10 ms and does not resync.
// A header that arrives ahead of its payload desynchronizes the stream and can
// overflow the reader's buffer, so header and payload go out in one send that
// the kernel queues as a single buffer.
bool WriteA2dpPcm(int fd, const int16_t* samples, size_t bytes) {
  if (bytes == 0 || (bytes % kA2dpPcmAlign) != 0 || bytes > kMixFrames * 4) {
    errno = EINVAL;
    return false;
  }
  uint32_t packet[2 + kMixFrames];
  packet[0] = kA2dpCodecPcm;
  packet[1] = static_cast<uint32_t>(bytes);
  memcpy(&packet[2], samples, bytes);
  const size_t total = 2 * sizeof(uint32_t) + bytes;

  pollfd pfd;
  pfd.fd = fd;
  pfd.events = POLLOUT;
  pfd.revents = 0;
  int ready;
  do {
    ready = poll(&pfd, 1, kA2dpWriteTimeoutMs);
  } while (ready < 0 && errno == EINTR);
  if (ready == 0) {
    errno = ETIMEDOUT;
    return false;
  }
  if (ready < 0) {
    return false;
  }
  ssize_t n;
  do {
    n = send(fd, packet, total, MSG_DONTWAIT | MSG_NOSIGNAL);
  } while (n < 0 && errno == EINTR);
  if (n < 0) {
    return false;
  }
  if (static_cast<size_t>(n) != total) {
    errno = EIO;
    return false;
  }
  return true;
}

bool A2dpCommand(int ctrl, uint8_t cmd) {
  if (!WriteFull(ctrl, &cmd, 1)) {
    return false;
  }
  uint8_t ack = 0xff;
  if (!ReadFull(ctrl, &ack, 1)) {
    return false;
  }
  logi("classic a2dp cmd %u ack %u", cmd, ack);
  return ack == kAckSuccess;
}

int StartA2dpStream(int* ctrl_out, int* data_out) {
  int ctrl = ConnectUnix(kCtrlPath);
  if (ctrl < 0) {
    loge("classic a2dp ctrl connect failed: %s", strerror(errno));
    return -1;
  }
  timeval timeout;
  timeout.tv_sec = kA2dpCtrlTimeoutSec;
  timeout.tv_usec = 0;
  setsockopt(ctrl, SOL_SOCKET, SO_RCVTIMEO, &timeout, sizeof(timeout));
  setsockopt(ctrl, SOL_SOCKET, SO_SNDTIMEO, &timeout, sizeof(timeout));
  if (!A2dpCommand(ctrl, kCmdCheckReady) || !A2dpCommand(ctrl, kCmdStart)) {
    close(ctrl);
    return -1;
  }
  int data = -1;
  for (int i = 0; i < 20 && data < 0; i++) {
    data = ConnectUnix(kDataPath);
    if (data < 0) {
      usleep(100000);
    }
  }
  if (data < 0) {
    loge("classic a2dp data connect failed: %s", strerror(errno));
    (void) A2dpCommand(ctrl, kCmdStop);
    close(ctrl);
    return -1;
  }
  *ctrl_out = ctrl;
  *data_out = data;
  logi("classic a2dp audio stream started");
  return 0;
}

void StopA2dpStream(int* ctrl, int* data) {
  if (*data >= 0) {
    close(*data);
    *data = -1;
  }
  if (*ctrl >= 0) {
    (void) A2dpCommand(*ctrl, kCmdStop);
    close(*ctrl);
    *ctrl = -1;
  }
}

void AppendResampled(const int16_t* in,
                     size_t frames,
                     int channels,
                     int in_rate,
                     double* phase,
                     std::vector<int16_t>* out) {
  if (!in || frames == 0 || channels <= 0 || in_rate <= 0) {
    return;
  }
  const double step = static_cast<double>(in_rate) / static_cast<double>(kOutRate);
  while (*phase < static_cast<double>(frames)) {
    size_t index = static_cast<size_t>(*phase);
    if (index >= frames) {
      break;
    }
    int16_t left = 0;
    int16_t right = 0;
    if (channels == 1) {
      left = in[index];
      right = left;
    } else {
      left = in[index * channels];
      right = in[index * channels + 1];
    }
    out->push_back(left);
    out->push_back(right);
    *phase += step;
  }
  *phase -= static_cast<double>(frames);
  if (*phase < 0) {
    *phase = 0;
  }
}

uint64_t NowUs() {
  timespec ts;
  clock_gettime(CLOCK_MONOTONIC, &ts);
  return static_cast<uint64_t>(ts.tv_sec) * 1000000ull + static_cast<uint64_t>(ts.tv_nsec) / 1000ull;
}

void CloseClient(Client* client) {
  if (client->fd >= 0) {
    close(client->fd);
  }
  *client = Client();
}

bool HeaderOk(const PcmHeader& header) {
  return header.magic == kPcmMagic &&
         header.bits == 16 &&
         header.channels > 0 &&
         header.channels <= 2 &&
         header.rate >= 8000 &&
         header.rate <= 48000;
}

void ConsumeIncoming(Client* client) {
  if (!client->ready) {
    if (client->incoming.size() < sizeof(PcmHeader)) {
      return;
    }
    memcpy(&client->header, client->incoming.data(), sizeof(PcmHeader));
    client->incoming.erase(client->incoming.begin(),
                           client->incoming.begin() + sizeof(PcmHeader));
    if (!HeaderOk(client->header)) {
      loge("classic pcm client sent a bad header");
      CloseClient(client);
      return;
    }
    client->ready = true;
    logi("classic pcm client rate %u channels %u", client->header.rate, client->header.channels);
  }
  size_t frame_bytes = static_cast<size_t>(client->header.channels) * sizeof(int16_t);
  size_t frames = client->incoming.size() / frame_bytes;
  if (frames == 0) {
    return;
  }
  AppendResampled(reinterpret_cast<const int16_t*>(client->incoming.data()),
                  frames,
                  client->header.channels,
                  static_cast<int>(client->header.rate),
                  &client->phase,
                  &client->queued);
  client->incoming.erase(client->incoming.begin(),
                         client->incoming.begin() + frames * frame_bytes);
}

bool ReadClient(Client* client) {
  if (client->fd < 0) {
    return false;
  }
  if (client->ready && client->queued.size() / 2 >= kQueueLimitFrames) {
    return true;
  }
  uint8_t buf[2048];
  while (true) {
    ssize_t n = read(client->fd, buf, sizeof(buf));
    if (n < 0) {
      if (errno == EAGAIN || errno == EWOULDBLOCK || errno == EINTR) {
        return true;
      }
      CloseClient(client);
      return false;
    }
    if (n == 0) {
      CloseClient(client);
      return false;
    }
    client->incoming.insert(client->incoming.end(), buf, buf + n);
    ConsumeIncoming(client);
    if (client->fd < 0) {
      return false;
    }
    if (client->ready && client->queued.size() / 2 >= kQueueLimitFrames) {
      return true;
    }
  }
}

int16_t ClipSample(int32_t sample) {
  if (sample > 32767) {
    return 32767;
  }
  if (sample < -32768) {
    return -32768;
  }
  return static_cast<int16_t>(sample);
}

void MixChunk(std::vector<Client>* clients, std::vector<int16_t>* mixed) {
  mixed->assign(kMixFrames * 2, 0);
  for (Client& client : *clients) {
    if (client.fd < 0 || !client.ready) {
      continue;
    }
    size_t frames = client.queued.size() / 2;
    if (frames > kMixFrames) {
      frames = kMixFrames;
    }
    for (size_t i = 0; i < frames; i++) {
      int32_t left = (*mixed)[i * 2] + client.queued[i * 2];
      int32_t right = (*mixed)[i * 2 + 1] + client.queued[i * 2 + 1];
      (*mixed)[i * 2] = ClipSample(left);
      (*mixed)[i * 2 + 1] = ClipSample(right);
    }
    if (frames > 0) {
      client.queued.erase(client.queued.begin(), client.queued.begin() + frames * 2);
    }
  }
}

void AudioThread() {
  WriteRoute(false);
  unlink(kPcmPath);
  int server = socket(AF_UNIX, SOCK_STREAM, 0);
  if (server < 0) {
    loge("classic pcm socket failed");
    return;
  }
  sockaddr_un addr;
  memset(&addr, 0, sizeof(addr));
  addr.sun_family = AF_UNIX;
  strncpy(addr.sun_path, kPcmPath, sizeof(addr.sun_path) - 1);
  if (bind(server, reinterpret_cast<sockaddr*>(&addr), sizeof(addr)) < 0 ||
      listen(server, 4) < 0) {
    loge("classic pcm bind failed: %s", strerror(errno));
    close(server);
    return;
  }
  chmod(kPcmPath, 0666);
  SetNonblock(server);
  logi("classic pcm bridge ready");

  std::vector<Client> clients;
  std::vector<int16_t> mixed;
  bool routed = false;
  int ctrl = -1;
  int data = -1;
  uint64_t stream_start = 0;
  uint64_t frames_sent = 0;
  uint64_t retry_at = 0;

  while (true) {
    bool connected = ClassicSpeakerConnected();
    if (connected != routed) {
      WriteRoute(connected);
      routed = connected;
      logi("classic speaker route %s", connected ? "bluetooth" : "internal");
      if (!connected) {
        StopA2dpStream(&ctrl, &data);
        for (Client& client : clients) {
          CloseClient(&client);
        }
        clients.clear();
        stream_start = 0;
        frames_sent = 0;
      }
    }

    fd_set fds;
    FD_ZERO(&fds);
    FD_SET(server, &fds);
    int maxfd = server;
    for (const Client& client : clients) {
      if (client.fd >= 0 && client.queued.size() / 2 < kQueueLimitFrames) {
        FD_SET(client.fd, &fds);
        if (client.fd > maxfd) {
          maxfd = client.fd;
        }
      }
    }
    timeval tv;
    tv.tv_sec = 0;
    tv.tv_usec = 5000;
    int ready = select(maxfd + 1, &fds, nullptr, nullptr, &tv);
    if (ready > 0 && FD_ISSET(server, &fds)) {
      int client_fd = accept(server, nullptr, nullptr);
      if (client_fd >= 0) {
        if (!connected || clients.size() >= kMaxClients) {
          close(client_fd);
        } else {
          SetNonblock(client_fd);
          ShrinkSocket(client_fd);
          Client client;
          client.fd = client_fd;
          clients.push_back(client);
        }
      }
    }
    for (Client& client : clients) {
      if (client.fd >= 0) {
        ReadClient(&client);
      }
    }
    for (size_t i = 0; i < clients.size();) {
      if (clients[i].fd < 0) {
        clients.erase(clients.begin() + static_cast<long>(i));
      } else {
        i++;
      }
    }

    if (!connected) {
      ClassicMicSetA2dpIdle(true);
      continue;
    }
    bool paused = ClassicMicActive();
    if (paused) {
      // Headsets cannot stream A2DP while their microphone link is open.
      if (data >= 0) {
        StopA2dpStream(&ctrl, &data);
      }
      ClassicMicSetA2dpIdle(true);
      retry_at = NowUs() + 300000;
    }
    if (data < 0) {
      if (NowUs() < retry_at) {
        // Keep draining clients in real time while the stream is down.
        uint64_t drop_due = (NowUs() - stream_start) * static_cast<uint64_t>(kOutRate) / 1000000ull;
        if (drop_due > frames_sent + kMaxCatchUpFrames) {
          stream_start = NowUs();
          frames_sent = 0;
          drop_due = 0;
        }
        while (frames_sent + kMixFrames <= drop_due) {
          MixChunk(&clients, &mixed);
          frames_sent += kMixFrames;
        }
        continue;
      }
      ClassicMicSetA2dpIdle(false);
      if (StartA2dpStream(&ctrl, &data) < 0) {
        ClassicMicSetA2dpIdle(true);
        stream_start = NowUs();
        frames_sent = 0;
        retry_at = stream_start + 500000;
        continue;
      }
      stream_start = NowUs();
      frames_sent = 0;
    }

    uint64_t now = NowUs();
    uint64_t due = (now - stream_start) * static_cast<uint64_t>(kOutRate) / 1000000ull;
    if (due > frames_sent + kMaxCatchUpFrames) {
      stream_start = now;
      frames_sent = 0;
      due = 0;
    }
    while (frames_sent + kMixFrames <= due + (kMixFrames / 2)) {
      MixChunk(&clients, &mixed);
      if (!WriteA2dpPcm(data, mixed.data(), mixed.size() * sizeof(int16_t))) {
        loge("classic a2dp pcm write failed: %s", strerror(errno));
        StopA2dpStream(&ctrl, &data);
        ClassicMicSetA2dpIdle(true);
        stream_start = NowUs();
        frames_sent = 0;
        retry_at = stream_start + 500000;
        break;
      }
      frames_sent += kMixFrames;
    }
  }
}

}  // namespace

void ClassicAudioStart() {
  bool expected = false;
  if (!sAudioStarted.compare_exchange_strong(expected, true)) {
    return;
  }
  std::thread(AudioThread).detach();
}

}  // namespace BluetoothStack
}  // namespace Anki
