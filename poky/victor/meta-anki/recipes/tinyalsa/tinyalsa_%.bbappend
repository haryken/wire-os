# Keep the stock player for the Bluetooth wrapper installed by wire-bt-audio.
do_install:append() {
    if [ -e ${D}${bindir}/tinyplay ]; then
        mv ${D}${bindir}/tinyplay ${D}${bindir}/tinyplay.stock
    fi
}
