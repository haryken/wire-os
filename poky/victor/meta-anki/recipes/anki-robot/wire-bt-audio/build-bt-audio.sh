#!/bin/bash
# Build the Bluetooth speaker pieces with the same Vicos SDK and -O0 flags
# that were verified on the robot. Clang at higher optimization dropped ARM
# epilogues in ankibluetoothd.
set -euo pipefail

ROOT="${WORKSPACE:?WORKSPACE is required}"
OUT="${1:?output directory is required}"

SDK=""
for cand in \
  "${HOME}/.anki/vicos-sdk/dist/5.3.0-r07" \
  "${ROOT}/anki-deps/vicos-sdk/dist/5.3.0-r07"
do
  if [ -x "${cand}/prebuilt/bin/arm-oe-linux-gnueabi-clang++" ]; then
    SDK="${cand}"
    break
  fi
done
if [ -z "${SDK}" ]; then
  echo "Vicos SDK 5.3.0-r07 not found" >&2
  exit 1
fi

SYSROOT="${SDK}/sysroot"
CC="${SDK}/prebuilt/bin/arm-oe-linux-gnueabi-clang"
CXX="${SDK}/prebuilt/bin/arm-oe-linux-gnueabi-clang++"
COMMON="${ROOT}/anki/anki-ble/common"
BTD="${ROOT}/anki/anki-ble/ankibluetoothd"
INCS="-I${COMMON} -I${BTD} -I${ROOT}/vendor/qcom/opensource/bluetooth/hal/include -I${ROOT}/vendor/qcom/opensource/bluetooth/vhal/include -I${ROOT}/system/core/include -I${SYSROOT}/usr/include"
CFLAGS="--sysroot=${SYSROOT} -O0 -g -D_GNU_SOURCE -DLINUX -std=c11 -D_GLIBCXX_USE_CXX11_ABI=0 ${INCS}"
CXXFLAGS="--sysroot=${SYSROOT} -O0 -g -D_GNU_SOURCE -std=gnu++14 -fno-rtti -fno-use-cxa-atexit -D_GLIBCXX_USE_CXX11_ABI=0 ${INCS}"

mkdir -p "${OUT}"
OBJ="${OUT}/obj"
rm -rf "${OBJ}"
mkdir -p "${OBJ}"

${CXX} ${CXXFLAGS} -c "${BTD}/main.cpp" -o "${OBJ}/main.o"
${CXX} ${CXXFLAGS} -c "${BTD}/btstack.cpp" -o "${OBJ}/btstack.o"
${CXX} ${CXXFLAGS} -c "${BTD}/classic_speaker.cpp" -o "${OBJ}/classic_speaker.o"
${CXX} ${CXXFLAGS} -c "${BTD}/classic_audio.cpp" -o "${OBJ}/classic_audio.o"
${CXX} ${CXXFLAGS} -c "${BTD}/classic_mic.cpp" -o "${OBJ}/classic_mic.o"
${CXX} ${CXXFLAGS} -c "${BTD}/btutils.cpp" -o "${OBJ}/btutils.o"
${CXX} ${CXXFLAGS} -c "${BTD}/agent.cpp" -o "${OBJ}/agent.o"
${CXX} ${CXXFLAGS} -c "${BTD}/device_info.cpp" -o "${OBJ}/device_info.o"
${CXX} ${CXXFLAGS} -c "${COMMON}/fileutils.cpp" -o "${OBJ}/fileutils.o"
${CXX} ${CXXFLAGS} -c "${COMMON}/taskExecutor.cpp" -o "${OBJ}/taskExecutor.o"
${CXX} ${CXXFLAGS} -c "${COMMON}/log.cpp" -o "${OBJ}/log.o"
${CC} ${CFLAGS} -c "${COMMON}/static_ev.c" -o "${OBJ}/static_ev.o"
${CXX} ${CXXFLAGS} -c "${COMMON}/ipc-server.cpp" -o "${OBJ}/ipc-server.o"
${CXX} ${CXXFLAGS} -c "${COMMON}/ipc.cpp" -o "${OBJ}/ipc.o"
${CXX} ${CXXFLAGS} -c "${COMMON}/memutils.cpp" -o "${OBJ}/memutils.o"
${CXX} ${CXXFLAGS} -c "${COMMON}/stringutils.cpp" -o "${OBJ}/stringutils.o"
${CC} ${CFLAGS} -c "${COMMON}/strlcpy.c" -o "${OBJ}/strlcpy.o"
${CC} ${CFLAGS} -c "${COMMON}/properties_compat.c" -o "${OBJ}/properties_compat.o"

${CXX} --sysroot="${SYSROOT}" -O0 -g "${OBJ}"/*.o -lpthread -lhardware -lcutils -o "${OUT}/ankibluetoothd"
${CC} --sysroot="${SYSROOT}" -O2 -shared -fPIC -o "${OUT}/libwirebtaudio.so" "${BTD}/wire_bt_audio.c" -ldl -lasound
${CC} --sysroot="${SYSROOT}" -O2 -o "${OUT}/xiaozhi-play" "${ROOT}/anki/vic-cloudless/extra/xiaozhi-play.c" -ltinyalsa
${CC} --sysroot="${SYSROOT}" -O2 -o "${OUT}/bt-mic-cap" "${ROOT}/anki/vic-cloudless/extra/bt-mic-cap.c" -ltinyalsa
${CC} --sysroot="${SYSROOT}" -O2 -o "${OUT}/tinyplay" "${ROOT}/anki/vic-cloudless/extra/tinyplay-bt.c"

echo "wire-bt-audio build ok"
