# Camera Open Source packages
include ${BASEMACHINE}/${BASEMACHINE}-anki-robot-image.inc
require include/mdm-bootimg.inc

ROOTFS_POSTPROCESS_COMMAND += ' read_only_robot_rootfs_hook;'
ROOTFS_POSTPROCESS_COMMAND += ' wire_bt_audio_rootfs_hook;'

# Swap in the Bluetooth speaker daemon and the tinyplay wrapper. The wrapper
# falls back to the stock player at ${bindir}/tinyplay.stock.
wire_bt_audio_rootfs_hook () {
	stage=${IMAGE_ROOTFS}${libdir}/wire-bt-audio
	bin=${IMAGE_ROOTFS}${bindir}
	if [ ! -f $stage/ankibluetoothd ] || [ ! -f $stage/tinyplay ]; then
		bbfatal "wire-bt-audio binaries are missing from the rootfs"
	fi
	if [ ! -e $bin/tinyplay.stock ]; then
		if [ ! -e $bin/tinyplay ]; then
			bbfatal "stock tinyplay is missing from the rootfs"
		fi
		mv $bin/tinyplay $bin/tinyplay.stock
	fi
	mv -f $stage/tinyplay $bin/tinyplay
	mv -f $stage/ankibluetoothd $bin/ankibluetoothd
	rmdir $stage
}

# A hook function to support read-only-rootfs IMAGE_FEATURES
read_only_robot_rootfs_hook () {
	if [ -e ${IMAGE_ROOTFS}/etc/default/ssh ]; then
		echo 'SYSCONFDIR=/data/ssh' > ${IMAGE_ROOTFS}/etc/default/ssh
	fi
	echo "ro.anki.product.name=${ANKI_PRODUCT_NAME}" >> ${IMAGE_ROOTFS}/build.prop
}
