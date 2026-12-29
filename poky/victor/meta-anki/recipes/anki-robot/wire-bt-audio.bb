DESCRIPTION = "Bluetooth speaker audio routing for Vector"
LICENSE = "Anki-Inc.-Proprietary"
LIC_FILES_CHKSUM = "file://${COREBASE}/../victor/meta-qcom/files/anki-licenses/\
Anki-Inc.-Proprietary;md5=4b03b8ffef1b70b13d869dbce43e8f09"

SRC_URI = "file://build-bt-audio.sh \
           file://bt-audio.conf"

S = "${UNPACKDIR}"

inherit externalsrc
EXTERNALSRC = "${WORKSPACE}/anki/anki-ble"

DEPENDS += "libhardware libcutils"

do_compile[nostamp] = "1"
do_compile() {
    export HOME="${HOME}"
    export WORKSPACE="${WORKSPACE}"
    bash ${THISDIR}/wire-bt-audio/build-bt-audio.sh ${B}
}

do_install() {
    install -d ${D}${bindir}
    install -d ${D}${libdir}
    install -d ${D}/anki/bin
    install -d ${D}${sysconfdir}/systemd/system/vic-anim.service.d

    install -m 0755 ${B}/ankibluetoothd ${D}${bindir}/ankibluetoothd
    install -m 0755 ${B}/tinyplay ${D}${bindir}/tinyplay
    install -m 0755 ${B}/libwirebtaudio.so ${D}${libdir}/libwirebtaudio.so
    install -m 0755 ${B}/xiaozhi-play ${D}/anki/bin/xiaozhi-play
    install -m 0644 ${THISDIR}/wire-bt-audio/bt-audio.conf ${D}${sysconfdir}/systemd/system/vic-anim.service.d/bt-audio.conf
}

FILES:${PN} += "${bindir}/ankibluetoothd"
FILES:${PN} += "${bindir}/tinyplay"
FILES:${PN} += "${libdir}/libwirebtaudio.so"
FILES:${PN} += "/anki/bin/xiaozhi-play"
FILES:${PN} += "${sysconfdir}/systemd/system/vic-anim.service.d/bt-audio.conf"

RDEPENDS:${PN} += "tinyalsa"

INSANE_SKIP:${PN} += "already-stripped ldflags libdir"
INHIBIT_PACKAGE_STRIP = "1"
INHIBIT_PACKAGE_DEBUG_SPLIT = "1"
