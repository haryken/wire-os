#pragma once

#include "ipc.h"

#include <hardware/bluetooth.h>

#include <string>
#include <vector>

namespace Anki {
namespace BluetoothStack {

using ClassicNotify = void (*)();

void ClassicSetNotify(ClassicNotify cb);
void ClassicSpeakerInit();
void ClassicSpeakerCleanup();

void ClassicOnDeviceFound(int num_properties, bt_property_t* properties);
void ClassicOnRemoteProperties(bt_status_t status,
                               bt_bdaddr_t* addr,
                               int num_properties,
                               bt_property_t* properties);
void ClassicOnBondState(bt_status_t status, bt_bdaddr_t* addr, bt_bond_state_t state);
void ClassicOnAclState(bt_status_t status, bt_bdaddr_t* addr, bt_acl_state_t state);
void ClassicOnDiscoveryState(bt_discovery_state_t state);
void ClassicOnPinRequest(bt_bdaddr_t* addr, bt_bdname_t* name, uint32_t cod, bool min_16_digit);
void ClassicOnSspRequest(bt_bdaddr_t* addr,
                         bt_bdname_t* name,
                         uint32_t cod,
                         bt_ssp_variant_t variant,
                         uint32_t pass_key);

bool ClassicStartScan();
void ClassicStopScan();
bool ClassicConnect(const std::string& address);
void ClassicDisconnect(const std::string& address);
void ClassicForget(const std::string& address);

void ClassicSnapshot(int* scanning, std::vector<BluetoothDaemon::ClassicDeviceRecord>* records);
BluetoothDaemon::OnClassicStatusArgs ClassicStatus();
bool ClassicSpeakerConnected();
void ClassicAudioStart();
void ClassicMicStart();
void ClassicMicStop();
bool ClassicMicActive();
void ClassicMicSetA2dpIdle(bool idle);

}  // namespace BluetoothStack
}  // namespace Anki
