# The speaker daemon is built by wire-bt-audio. Drop the stock prebuilt binary
# so the two packages do not install the same path.
do_prebuilt_install:append() {
    rm -f ${D}${bindir}/ankibluetoothd
}
