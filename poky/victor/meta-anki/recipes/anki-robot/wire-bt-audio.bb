DESCRIPTION = "Bluetooth speaker audio routing for Vector"
LICENSE = "Anki-Inc.-Proprietary"
LIC_FILES_CHKSUM = "file://${COREBASE}/../victor/meta-qcom/files/anki-licenses/\
Anki-Inc.-Proprietary;md5=4b03b8ffef1b70b13d869dbce43e8f09"

SRC_URI = "file://build-bt-audio.sh \
           file://bt-audio.conf"

S = "${UNPACKDIR}"

inherit externalsrc
EXTERNALSRC = "${WORKSPACE}/anki/anki-ble"

DEPENDS += "libhardware libcutils alsa-lib tinyalsa"

do_compile[nostamp] = "1"
do_compile() {
    export HOME="${HOME}"
    export WORKSPACE="${WORKSPACE}"
    bash ${THISDIR}/wire-bt-audio/build-bt-audio.sh ${B}
}

do_install() {
    install -d ${D}${libdir}/${BPN}
    install -d ${D}/anki/bin
    install -d ${D}${sysconfdir}/systemd/system/vic-anim.service.d

    # Staged here and moved into ${bindir} by wire_bt_audio_rootfs_hook, so the
    # stock ankibluetoothd and tinyalsa packages cannot overwrite them.
    install -m 0755 ${B}/ankibluetoothd ${D}${libdir}/${BPN}/ankibluetoothd
    install -m 0755 ${B}/tinyplay ${D}${libdir}/${BPN}/tinyplay
    install -m 0755 ${B}/libwirebtaudio.so ${D}${libdir}/libwirebtaudio.so
    install -m 0755 ${B}/xiaozhi-play ${D}/anki/bin/xiaozhi-play
    install -m 0755 ${B}/bt-mic-cap ${D}/anki/bin/bt-mic-cap
    install -m 0644 ${THISDIR}/wire-bt-audio/bt-audio.conf ${D}${sysconfdir}/systemd/system/vic-anim.service.d/bt-audio.conf
}

# libwirebtaudio.so is an unversioned LD_PRELOAD library and belongs in the
# runtime package.
SOLIBS = ".so"
FILES_SOLIBSDEV = ""

FILES:${PN} += "${libdir}/${BPN}"
FILES:${PN} += "${libdir}/libwirebtaudio.so"
FILES:${PN} += "/anki/bin/xiaozhi-play"
FILES:${PN} += "/anki/bin/bt-mic-cap"
FILES:${PN} += "${sysconfdir}/systemd/system/vic-anim.service.d/bt-audio.conf"

RDEPENDS:${PN} += "tinyalsa alsa-lib libhardware libcutils"

# libc++.so.1, libc++abi.so.1 and libunwind.so.1 come from victor, which
# excludes its libraries from shlib tracking.
INSANE_SKIP:${PN} += "already-stripped ldflags libdir file-rdeps"
INHIBIT_PACKAGE_STRIP = "1"
INHIBIT_PACKAGE_DEBUG_SPLIT = "1"
