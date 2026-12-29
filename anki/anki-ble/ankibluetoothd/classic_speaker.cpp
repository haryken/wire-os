#include "classic_speaker.h"

#include "btstack.h"
#include "btutils.h"
#include "log.h"
#include "strlcpy.h"

#include <hardware/bt_av.h>
#include <hardware/bt_rc.h>

#include <algorithm>
#include <cctype>
#include <chrono>
#include <cstring>
#include <map>
#include <mutex>
#include <string>
#include <thread>
#include <vector>

namespace Anki {
namespace BluetoothStack {

namespace {

const int kTransportBredr = 1;
const size_t kMaxClassicDevices = 32;
const int kScanSeconds = 12;

struct ClassicDev {
  std::string address;
  std::string name;
  int rssi = 0;
  int cod = 0;
  int type = 0;
  bool bonded = false;
  bool seen = false;
};

std::mutex sMutex;
ClassicNotify sNotify = nullptr;
const btav_interface_t* sAv = nullptr;
const btrc_interface_t* sRc = nullptr;
bool sAvReady = false;
bool sScanning = false;
bool sBonding = false;
bool sConnected = false;
int sScanGen = 0;
std::string sPending;
std::string sConnectedAddr;
std::string sConnectedName;
std::string sError;
std::map<std::string, ClassicDev> sDevices;

void Notify() {
  ClassicNotify cb = nullptr;
  {
    std::lock_guard<std::mutex> lock(sMutex);
    cb = sNotify;
  }
  if (cb) {
    cb();
  }
}

std::string NormalizeAddress(const std::string& address) {
  std::string out = address;
  std::transform(out.begin(), out.end(), out.begin(), [](unsigned char c) {
    return static_cast<char>(std::tolower(c));
  });
  return out;
}

bool ValidAddress(const std::string& address) {
  if (address.size() != 17) {
    return false;
  }
  for (size_t i = 0; i < address.size(); i++) {
    if ((i % 3) == 2) {
      if (address[i] != ':') {
        return false;
      }
    } else if (!std::isxdigit(static_cast<unsigned char>(address[i]))) {
      return false;
    }
  }
  return true;
}

std::string CleanName(const uint8_t* name, int len) {
  if (!name || len <= 0) {
    return "";
  }
  std::string out;
  for (int i = 0; i < len && name[i] != 0; i++) {
    unsigned char c = name[i];
    if (c >= 32 && c != 127) {
      out.push_back(static_cast<char>(c));
    }
  }
  if (out.size() >= BluetoothDaemon::kClassicNameSize) {
    out.resize(BluetoothDaemon::kClassicNameSize - 1);
  }
  return out;
}

bool IsAudioClass(int cod) {
  return (cod & 0x1F00) == 0x0400;
}

bool KeepDevice(const ClassicDev& dev) {
  if (dev.type == BT_DEVICE_DEVTYPE_BLE) {
    return false;
  }
  if (dev.bonded || IsAudioClass(dev.cod)) {
    return true;
  }
  if (!dev.name.empty() && (dev.type == BT_DEVICE_DEVTYPE_BREDR ||
                            dev.type == BT_DEVICE_DEVTYPE_DUAL ||
                            dev.type == 0)) {
    return true;
  }
  return false;
}

void SetErrorLocked(const std::string& error) {
  sError = error;
}

void ApplyPropertiesLocked(ClassicDev* dev, int num_properties, bt_property_t* properties) {
  if (!dev || !properties) {
    return;
  }
  for (int i = 0; i < num_properties; i++) {
    const bt_property_t& prop = properties[i];
    if (!prop.val || prop.len <= 0) {
      continue;
    }
    switch (prop.type) {
      case BT_PROPERTY_BDADDR: {
        if (prop.len >= static_cast<int>(sizeof(bt_bdaddr_t))) {
          dev->address = NormalizeAddress(
              bt_bdaddr_t_to_string(static_cast<bt_bdaddr_t*>(prop.val)));
        }
        break;
      }
      case BT_PROPERTY_BDNAME:
      case BT_PROPERTY_REMOTE_FRIENDLY_NAME: {
        std::string name = CleanName(static_cast<uint8_t*>(prop.val), prop.len);
        if (!name.empty()) {
          dev->name = name;
        }
        break;
      }
      case BT_PROPERTY_REMOTE_RSSI: {
        if (prop.len >= static_cast<int>(sizeof(int32_t))) {
          dev->rssi = *static_cast<int32_t*>(prop.val);
        }
        break;
      }
      case BT_PROPERTY_CLASS_OF_DEVICE: {
        if (prop.len >= static_cast<int>(sizeof(uint32_t))) {
          dev->cod = static_cast<int>(*static_cast<uint32_t*>(prop.val));
        }
        break;
      }
      case BT_PROPERTY_TYPE_OF_DEVICE: {
        if (prop.len >= static_cast<int>(sizeof(bt_device_type_t))) {
          dev->type = static_cast<int>(*static_cast<bt_device_type_t*>(prop.val));
        }
        break;
      }
      default:
        break;
    }
  }
}

bool ConnectA2dp(const std::string& address) {
  const bt_interface_t* iface = GetBtInterface();
  const btav_interface_t* av = nullptr;
  {
    std::lock_guard<std::mutex> lock(sMutex);
    if (!iface || !sAv || !sAvReady) {
      SetErrorLocked("A2DP chua san sang");
      sBonding = false;
      return false;
    }
    av = sAv;
  }
  bt_bdaddr_t bda;
  bt_bdaddr_t_from_string(address, &bda);
  bt_status_t status = av->connect(&bda);
  std::lock_guard<std::mutex> lock(sMutex);
  if (status != BT_STATUS_SUCCESS && status != BT_STATUS_DONE) {
    loge("classic a2dp connect %s failed: %s",
         address.c_str(), bt_status_t_to_string(status).c_str());
    SetErrorLocked("Khong ket noi duoc loa");
    sBonding = false;
    return false;
  }
  sBonding = false;
  sPending = address;
  logi("classic a2dp connect requested for %s", address.c_str());
  return true;
}

void AvConnectionCb(btav_connection_state_t state, bt_bdaddr_t* bd_addr) {
  if (!bd_addr) {
    return;
  }
  std::string address = NormalizeAddress(bt_bdaddr_t_to_string(bd_addr));
  {
    std::lock_guard<std::mutex> lock(sMutex);
    if (state == BTAV_CONNECTION_STATE_CONNECTED) {
      sConnected = true;
      sConnectedAddr = address;
      sBonding = false;
      sPending.clear();
      sError.clear();
      auto it = sDevices.find(address);
      if (it != sDevices.end()) {
        sConnectedName = it->second.name;
        it->second.bonded = true;
      }
      logi("classic speaker connected %s", address.c_str());
    } else if (state == BTAV_CONNECTION_STATE_DISCONNECTED) {
      if (sConnectedAddr == address || sConnectedAddr.empty()) {
        sConnected = false;
        sConnectedAddr.clear();
        sConnectedName.clear();
      }
      logi("classic speaker disconnected %s", address.c_str());
    }
  }
  Notify();
}

void AvAudioCb(btav_audio_state_t state, bt_bdaddr_t* bd_addr) {
  logi("classic a2dp audio state %d %s",
       static_cast<int>(state),
       bd_addr ? bt_bdaddr_t_to_string(bd_addr).c_str() : "");
}

btav_callbacks_t sAvCallbacks = {
    sizeof(btav_callbacks_t),
    AvConnectionCb,
    AvAudioCb,
    nullptr,
};

void RcCopyAddr(bt_bdaddr_t* out, bt_bdaddr_t* in) {
  if (!out) {
    return;
  }
  if (in) {
    memcpy(out, in, sizeof(bt_bdaddr_t));
    return;
  }
  memset(out, 0, sizeof(bt_bdaddr_t));
  std::string address;
  {
    std::lock_guard<std::mutex> lock(sMutex);
    address = sConnectedAddr;
  }
  if (!address.empty()) {
    bt_bdaddr_t_from_string(address, out);
  }
}

void RcRemoteFeaturesCb(bt_bdaddr_t* bd_addr, btrc_remote_features_t features) {
  logi("classic avrcp features %d %s",
       static_cast<int>(features),
       bd_addr ? bt_bdaddr_t_to_string(bd_addr).c_str() : "");
}

void RcGetPlayStatusCb() {
  if (!sRc || !sRc->get_play_status_rsp) {
    return;
  }
  bt_bdaddr_t addr;
  RcCopyAddr(&addr, nullptr);
  (void) sRc->get_play_status_rsp(BTRC_PLAYSTATE_PLAYING, 0, 0, &addr);
}

void RcListPlayerAppAttrCb() {
  if (!sRc || !sRc->list_player_app_attr_rsp) {
    return;
  }
  bt_bdaddr_t addr;
  RcCopyAddr(&addr, nullptr);
  (void) sRc->list_player_app_attr_rsp(0, nullptr, &addr);
}

void RcListPlayerAppValuesCb(btrc_player_attr_t attr_id) {
  (void) attr_id;
  if (!sRc || !sRc->list_player_app_value_rsp) {
    return;
  }
  bt_bdaddr_t addr;
  RcCopyAddr(&addr, nullptr);
  (void) sRc->list_player_app_value_rsp(0, nullptr, &addr);
}

void RcGetPlayerAppValueCb(uint8_t num_attr, btrc_player_attr_t* p_attrs) {
  (void) num_attr;
  (void) p_attrs;
  if (!sRc || !sRc->get_player_app_value_rsp) {
    return;
  }
  btrc_player_settings_t vals;
  memset(&vals, 0, sizeof(vals));
  bt_bdaddr_t addr;
  RcCopyAddr(&addr, nullptr);
  (void) sRc->get_player_app_value_rsp(&vals, &addr);
}

void RcGetElementAttrCb(uint8_t num_attr, btrc_media_attr_t* p_attrs) {
  if (!sRc || !sRc->get_element_attr_rsp) {
    return;
  }
  btrc_element_attr_val_t attrs[BTRC_MAX_ELEM_ATTR_SIZE];
  memset(attrs, 0, sizeof(attrs));
  uint8_t count = num_attr;
  if (count > BTRC_MAX_ELEM_ATTR_SIZE) {
    count = BTRC_MAX_ELEM_ATTR_SIZE;
  }
  if (count == 0 || !p_attrs) {
    count = 1;
    attrs[0].attr_id = BTRC_MEDIA_ATTR_TITLE;
    strlcpy(reinterpret_cast<char*>(attrs[0].text), "Vector", sizeof(attrs[0].text));
  } else {
    for (uint8_t i = 0; i < count; i++) {
      attrs[i].attr_id = p_attrs[i];
      if (p_attrs[i] == BTRC_MEDIA_ATTR_TITLE) {
        strlcpy(reinterpret_cast<char*>(attrs[i].text), "Vector", sizeof(attrs[i].text));
      }
    }
  }
  bt_bdaddr_t addr;
  RcCopyAddr(&addr, nullptr);
  (void) sRc->get_element_attr_rsp(count, attrs, &addr);
}

void RcRegisterNotificationCb(btrc_event_id_t event_id, uint32_t param) {
  (void) param;
  if (!sRc || !sRc->register_notification_rsp) {
    return;
  }
  btrc_register_notification_t rsp;
  memset(&rsp, 0, sizeof(rsp));
  if (event_id == BTRC_EVT_PLAY_STATUS_CHANGED) {
    rsp.play_status = BTRC_PLAYSTATE_PLAYING;
  }
  bt_bdaddr_t addr;
  RcCopyAddr(&addr, nullptr);
  (void) sRc->register_notification_rsp(event_id, BTRC_NOTIFICATION_TYPE_INTERIM, &rsp, &addr);
}

void RcVolumeChangeCb(uint8_t volume, uint8_t ctype) {
  logi("classic avrcp volume %u ctype %u", volume, ctype);
}

void RcPassthroughCb(int id, int key_state) {
  logi("classic avrcp key %d state %d", id, key_state);
}

btrc_callbacks_t sRcCallbacks = {
    sizeof(btrc_callbacks_t),
    RcRemoteFeaturesCb,
    RcGetPlayStatusCb,
    RcListPlayerAppAttrCb,
    RcListPlayerAppValuesCb,
    RcGetPlayerAppValueCb,
    nullptr,
    nullptr,
    nullptr,
    RcGetElementAttrCb,
    RcRegisterNotificationCb,
    RcVolumeChangeCb,
    RcPassthroughCb,
};

}  // namespace

void ClassicSetNotify(ClassicNotify cb) {
  std::lock_guard<std::mutex> lock(sMutex);
  sNotify = cb;
}

void ClassicSpeakerInit() {
  const bt_interface_t* iface = GetBtInterface();
  if (!iface) {
    loge("classic speaker init: no bluetooth interface");
    return;
  }
  const btav_interface_t* av =
      static_cast<const btav_interface_t*>(iface->get_profile_interface(BT_PROFILE_ADVANCED_AUDIO_ID));
  if (!av) {
    loge("classic speaker init: A2DP profile missing");
    std::lock_guard<std::mutex> lock(sMutex);
    sError = "A2DP chua san sang";
    return;
  }
  bt_status_t status = av->init(&sAvCallbacks);
  if (status != BT_STATUS_SUCCESS && status != BT_STATUS_DONE) {
    loge("classic speaker init failed: %s", bt_status_t_to_string(status).c_str());
    std::lock_guard<std::mutex> lock(sMutex);
    sError = "A2DP chua san sang";
    return;
  }
  {
    std::lock_guard<std::mutex> lock(sMutex);
    sAv = av;
    sAvReady = true;
    sError.clear();
  }
  const btrc_interface_t* rc =
      static_cast<const btrc_interface_t*>(iface->get_profile_interface(BT_PROFILE_AV_RC_ID));
  if (!rc || !rc->init) {
    loge("classic speaker init: AVRCP profile missing");
  } else {
    bt_status_t rc_status = rc->init(&sRcCallbacks);
    if (rc_status != BT_STATUS_SUCCESS && rc_status != BT_STATUS_DONE) {
      loge("classic avrcp init failed: %s", bt_status_t_to_string(rc_status).c_str());
    } else {
      sRc = rc;
      logi("classic speaker AVRCP ready");
    }
  }
  logi("classic speaker A2DP source ready");
  ClassicAudioStart();
  ClassicMicStart();
}

void ClassicSpeakerCleanup() {
  ClassicMicStop();
  const btav_interface_t* av = nullptr;
  {
    std::lock_guard<std::mutex> lock(sMutex);
    av = sAv;
    sAv = nullptr;
    sAvReady = false;
    sScanning = false;
    sConnected = false;
  }
  if (av && av->cleanup) {
    av->cleanup();
  }
}

void ClassicOnDeviceFound(int num_properties, bt_property_t* properties) {
  ClassicDev dev;
  ApplyPropertiesLocked(&dev, num_properties, properties);
  if (!ValidAddress(dev.address) || !KeepDevice(dev)) {
    return;
  }
  {
    std::lock_guard<std::mutex> lock(sMutex);
    if (!sScanning) {
      return;
    }
    auto it = sDevices.find(dev.address);
    if (it == sDevices.end()) {
      if (sDevices.size() >= kMaxClassicDevices) {
        return;
      }
      sDevices[dev.address] = dev;
      it = sDevices.find(dev.address);
    } else {
      if (!dev.name.empty()) {
        it->second.name = dev.name;
      }
      if (dev.rssi != 0) {
        it->second.rssi = dev.rssi;
      }
      if (dev.cod != 0) {
        it->second.cod = dev.cod;
      }
      if (dev.type != 0) {
        it->second.type = dev.type;
      }
    }
    it->second.seen = true;
    if (sConnected && sConnectedAddr == dev.address && !it->second.name.empty()) {
      sConnectedName = it->second.name;
    }
  }
  Notify();
}

void ClassicOnRemoteProperties(bt_status_t status,
                               bt_bdaddr_t* addr,
                               int num_properties,
                               bt_property_t* properties) {
  if (status != BT_STATUS_SUCCESS || !addr) {
    return;
  }
  ClassicDev parsed;
  parsed.address = NormalizeAddress(bt_bdaddr_t_to_string(addr));
  ApplyPropertiesLocked(&parsed, num_properties, properties);
  std::lock_guard<std::mutex> lock(sMutex);
  auto it = sDevices.find(parsed.address);
  if (it == sDevices.end()) {
    return;
  }
  if (!parsed.name.empty()) {
    it->second.name = parsed.name;
  }
  if (sConnectedAddr == parsed.address && !it->second.name.empty()) {
    sConnectedName = it->second.name;
  }
}

void ClassicOnBondState(bt_status_t status, bt_bdaddr_t* addr, bt_bond_state_t state) {
  if (!addr) {
    return;
  }
  std::string address = NormalizeAddress(bt_bdaddr_t_to_string(addr));
  bool should_connect = false;
  {
    std::lock_guard<std::mutex> lock(sMutex);
    auto found = sDevices.find(address);
    if (found == sDevices.end() && sPending != address) {
      return;
    }
    ClassicDev& dev = sDevices[address];
    dev.address = address;
    if (state == BT_BOND_STATE_BONDED && status == BT_STATUS_SUCCESS) {
      dev.bonded = true;
      if (sPending == address) {
        should_connect = true;
      }
    } else if (state == BT_BOND_STATE_NONE) {
      dev.bonded = false;
      if (sPending == address && sBonding) {
        sBonding = false;
        sPending.clear();
        SetErrorLocked("Ghep noi that bai");
      }
      if (sConnectedAddr == address) {
        sConnected = false;
        sConnectedAddr.clear();
        sConnectedName.clear();
      }
    } else if (state == BT_BOND_STATE_BONDING && sPending == address) {
      sBonding = true;
    }
  }
  if (should_connect) {
    (void) ConnectA2dp(address);
  }
  Notify();
}

void ClassicOnAclState(bt_status_t status, bt_bdaddr_t* addr, bt_acl_state_t state) {
  (void) status;
  if (!addr || state != BT_ACL_STATE_DISCONNECTED) {
    return;
  }
  std::string address = NormalizeAddress(bt_bdaddr_t_to_string(addr));
  {
    std::lock_guard<std::mutex> lock(sMutex);
    if (sConnectedAddr == address) {
      sConnected = false;
      sConnectedAddr.clear();
      sConnectedName.clear();
    }
  }
  Notify();
}

void ClassicOnDiscoveryState(bt_discovery_state_t state) {
  {
    std::lock_guard<std::mutex> lock(sMutex);
    sScanning = (state == BT_DISCOVERY_STARTED);
  }
  Notify();
}

void ClassicOnPinRequest(bt_bdaddr_t* addr, bt_bdname_t* name, uint32_t cod, bool min_16_digit) {
  (void) name;
  (void) cod;
  const bt_interface_t* iface = GetBtInterface();
  if (!iface || !addr) {
    return;
  }
  std::string address = NormalizeAddress(bt_bdaddr_t_to_string(addr));
  bool accept = false;
  {
    std::lock_guard<std::mutex> lock(sMutex);
    accept = (sPending == address);
  }
  bt_pin_code_t pin;
  memset(&pin, 0, sizeof(pin));
  uint8_t pin_len = 0;
  if (accept && !min_16_digit) {
    pin.pin[0] = '0';
    pin.pin[1] = '0';
    pin.pin[2] = '0';
    pin.pin[3] = '0';
    pin_len = 4;
  } else {
    accept = false;
  }
  logi("classic pin request %s accept=%d", address.c_str(), accept ? 1 : 0);
  iface->pin_reply(addr, accept ? 1 : 0, pin_len, &pin);
}

void ClassicOnSspRequest(bt_bdaddr_t* addr,
                         bt_bdname_t* name,
                         uint32_t cod,
                         bt_ssp_variant_t variant,
                         uint32_t pass_key) {
  (void) name;
  (void) cod;
  const bt_interface_t* iface = GetBtInterface();
  if (!iface || !addr) {
    return;
  }
  std::string address = NormalizeAddress(bt_bdaddr_t_to_string(addr));
  bool accept = false;
  {
    std::lock_guard<std::mutex> lock(sMutex);
    accept = (sPending == address);
  }
  uint32_t reply_key = 0;
  if (variant == BT_SSP_VARIANT_PASSKEY_ENTRY) {
    reply_key = pass_key;
  }
  logi("classic ssp request %s variant=%d accept=%d",
       address.c_str(), static_cast<int>(variant), accept ? 1 : 0);
  iface->ssp_reply(addr, variant, accept ? 1 : 0, reply_key);
}

bool ClassicStartScan() {
  const bt_interface_t* iface = GetBtInterface();
  if (!iface) {
    return false;
  }
  int gen = 0;
  {
    std::lock_guard<std::mutex> lock(sMutex);
    for (auto& item : sDevices) {
      item.second.seen = false;
    }
    sError.clear();
    sScanGen += 1;
    gen = sScanGen;
  }
  iface->cancel_discovery();
  int status = iface->start_discovery();
  if (status != BT_STATUS_SUCCESS && status != BT_STATUS_DONE) {
    loge("classic start_discovery failed: %s",
         bt_status_t_to_string(static_cast<bt_status_t>(status)).c_str());
    std::lock_guard<std::mutex> lock(sMutex);
    sScanning = false;
    sError = "Quet that bai";
    return false;
  }
  {
    std::lock_guard<std::mutex> lock(sMutex);
    sScanning = true;
  }
  std::thread([gen]() {
    std::this_thread::sleep_for(std::chrono::seconds(kScanSeconds));
    bool stop = false;
    {
      std::lock_guard<std::mutex> lock(sMutex);
      stop = (sScanGen == gen && sScanning);
    }
    if (stop) {
      ClassicStopScan();
    }
  }).detach();
  return true;
}

void ClassicStopScan() {
  const bt_interface_t* iface = GetBtInterface();
  {
    std::lock_guard<std::mutex> lock(sMutex);
    sScanGen += 1;
    sScanning = false;
  }
  if (iface) {
    iface->cancel_discovery();
  }
  Notify();
}

bool ClassicConnect(const std::string& address_in) {
  std::string address = NormalizeAddress(address_in);
  if (!ValidAddress(address)) {
    std::lock_guard<std::mutex> lock(sMutex);
    sError = "Dia chi khong hop le";
    return false;
  }
  const bt_interface_t* iface = GetBtInterface();
  if (!iface) {
    return false;
  }
  ClassicStopScan();

  std::string previous;
  bool already = false;
  bool bonded = false;
  {
    std::lock_guard<std::mutex> lock(sMutex);
    if (sConnected && sConnectedAddr == address) {
      already = true;
    } else if (sConnected) {
      previous = sConnectedAddr;
    }
    sPending = address;
    sBonding = true;
    sError.clear();
    auto it = sDevices.find(address);
    if (it != sDevices.end()) {
      bonded = it->second.bonded;
    }
  }
  if (already) {
    std::lock_guard<std::mutex> lock(sMutex);
    sBonding = false;
    sPending.clear();
    return true;
  }
  if (!previous.empty() && sAv && sAvReady) {
    bt_bdaddr_t prev;
    bt_bdaddr_t_from_string(previous, &prev);
    sAv->disconnect(&prev);
  }

  bool ok = false;
  if (bonded) {
    ok = ConnectA2dp(address);
  } else {
    bt_bdaddr_t bda;
    bt_bdaddr_t_from_string(address, &bda);
    int status = iface->create_bond(&bda, kTransportBredr);
    if (status == BT_STATUS_DONE) {
      {
        std::lock_guard<std::mutex> lock(sMutex);
        sDevices[address].address = address;
        sDevices[address].bonded = true;
      }
      ok = ConnectA2dp(address);
    } else if (status == BT_STATUS_SUCCESS) {
      ok = true;
      logi("classic bond started for %s", address.c_str());
    } else {
      std::lock_guard<std::mutex> lock(sMutex);
      sBonding = false;
      sPending.clear();
      sError = "Ghep noi that bai";
      loge("classic create_bond %s failed: %s",
           address.c_str(),
           bt_status_t_to_string(static_cast<bt_status_t>(status)).c_str());
      ok = false;
    }
  }
  return ok;
}

void ClassicDisconnect(const std::string& address_in) {
  std::string address = NormalizeAddress(address_in);
  {
    std::lock_guard<std::mutex> lock(sMutex);
    if (address.empty()) {
      address = sConnectedAddr;
    }
    sPending.clear();
    sBonding = false;
  }
  if (address.empty() || !sAv || !sAvReady) {
    return;
  }
  bt_bdaddr_t bda;
  bt_bdaddr_t_from_string(address, &bda);
  sAv->disconnect(&bda);
}

void ClassicForget(const std::string& address_in) {
  std::string address = NormalizeAddress(address_in);
  if (!ValidAddress(address)) {
    return;
  }
  ClassicDisconnect(address);
  const bt_interface_t* iface = GetBtInterface();
  if (iface) {
    bt_bdaddr_t bda;
    bt_bdaddr_t_from_string(address, &bda);
    iface->remove_bond(&bda);
  }
  std::lock_guard<std::mutex> lock(sMutex);
  auto it = sDevices.find(address);
  if (it != sDevices.end()) {
    it->second.bonded = false;
  }
}

void ClassicSnapshot(int* scanning, std::vector<BluetoothDaemon::ClassicDeviceRecord>* records) {
  std::lock_guard<std::mutex> lock(sMutex);
  if (scanning) {
    *scanning = sScanning ? 1 : 0;
  }
  if (!records) {
    return;
  }
  records->clear();
  for (const auto& item : sDevices) {
    const ClassicDev& dev = item.second;
    if (!dev.seen && !dev.bonded && !(sConnected && sConnectedAddr == dev.address)) {
      continue;
    }
    if (!KeepDevice(dev) && !dev.bonded) {
      continue;
    }
    BluetoothDaemon::ClassicDeviceRecord rec;
    memset(&rec, 0, sizeof(rec));
    strlcpy(rec.address, dev.address.c_str(), sizeof(rec.address));
    strlcpy(rec.name, dev.name.c_str(), sizeof(rec.name));
    rec.rssi = dev.rssi;
    rec.cod = dev.cod;
    rec.bonded = dev.bonded ? 1 : 0;
    rec.connected = (sConnected && sConnectedAddr == dev.address) ? 1 : 0;
    records->push_back(rec);
    if (records->size() >= kMaxClassicDevices) {
      break;
    }
  }
}

bool ClassicSpeakerConnected() {
  std::lock_guard<std::mutex> lock(sMutex);
  return sConnected;
}

BluetoothDaemon::OnClassicStatusArgs ClassicStatus() {
  BluetoothDaemon::OnClassicStatusArgs status;
  memset(&status, 0, sizeof(status));
  std::lock_guard<std::mutex> lock(sMutex);
  status.scanning = sScanning ? 1 : 0;
  status.bonding = sBonding ? 1 : 0;
  status.connected = sConnected ? 1 : 0;
  strlcpy(status.address, sConnectedAddr.c_str(), sizeof(status.address));
  strlcpy(status.name, sConnectedName.c_str(), sizeof(status.name));
  strlcpy(status.error, sError.c_str(), sizeof(status.error));
  return status;
}

}  // namespace BluetoothStack
}  // namespace Anki
