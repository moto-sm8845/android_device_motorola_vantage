#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

import subprocess
from os import path

from extract_utils.args import (
    parse_args,
)
from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)
from extract_utils.tools import (
    lineage_scripts_dir,
)

namespace_imports = [
    'device/motorola/sm8845-common',
    'vendor/motorola/sm8845-common',
    'hardware/qcom-caf/sm8850',
    'hardware/qcom-caf/wlan',
    'hardware/motorola',
    'vendor/qcom/opensource/commonsys-intf/display',
    'vendor/qcom/opensource/commonsys/display',
    'vendor/qcom/opensource/dataservices',
    'vendor/qcom/opensource/display',
]

lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
}

blob_fixups: blob_fixups_user_type = {
    'vendor/lib64/vendor.qti.hardware.camera.offlinecamera-service-impl.so': blob_fixup()
        .replace_needed('vendor.qti.hardware.camera.offlinecamera-V2-ndk.so', 'vendor.qti.hardware.camera.offlinecamera-V3-ndk.so')
        .remove_needed('android.hardware.graphics.allocator-V1-ndk.so'),
    'vendor/lib64/camera/components/com.qti.node.dewarp.so': blob_fixup()
        .remove_needed('android.hardware.graphics.allocator-V1-ndk.so'),
    'vendor/lib64/libgdix_tsa_vantage.so': blob_fixup()
        .fix_soname(),
    'vendor/lib64/libSnpeHtpV81CalculatorStub.so': blob_fixup()
        .fix_soname(),
    'vendor/etc/vintf/manifest/vendor.qti.camera.offlinecamera-impl.xml': blob_fixup()
        .regex_replace(r'<version>2</version>', '<version>3</version>'),
    'vendor/etc/init/vendor.qti.camera.provider-service_64.rc': blob_fixup()
        .regex_replace(r'\n[ \t]*interface aidl com\.motorola\.hardware\.camera\.postprocess\.IPostProcService/default', ''),
    'vendor/etc/public.libraries.txt': blob_fixup()
        .regex_replace(
            r'(?:libiqi_bridge|libportrait_repair_qnn|libarcsoft_turbo_hdr_raw|libarcsoft_turbo_hdr_raw_portrait|libarcsoft_turbo_fusion_raw_super_night|libarcsoft_turbo_fusion_raw_portrait_super_night|libarcsoft_tf_sr|libarcsoft_turbo_motion_capture_raw|libarcsoft_stellartrack|libarcsoft_tf_portrait_distortion_correction|libhyperzoom\.arcsoft|libarcsoft_dualcam_refocus_image|libarcsoft_dualcam_refocus_preview|libarcsoft_dualcam_refocus_image_8845|libarcsoft_dualcam_refocus_preview_8845)\.so\n',
            '',
        ),
    'vendor/lib64/libpostprocclient.moto.so': blob_fixup()
        .replace_needed('vendor.qti.hardware.camera.offlinecamera-V2-ndk.so', 'vendor.qti.hardware.camera.offlinecamera-V3-ndk.so')
        .replace_needed('android.hardware.camera.device-V2-ndk.so', 'android.hardware.camera.device-V3-ndk.so')
        .replace_needed('android.hardware.camera.metadata-V2-ndk.so', 'android.hardware.camera.metadata-V3-ndk.so')
        .replace_needed('android.hardware.graphics.common-V6-ndk.so', 'android.hardware.graphics.common-V7-ndk.so'),
    (
        'vendor/lib64/camera/components/com.qti.node.fd.so',
        'vendor/lib64/hw/camera.qcom.core.so',
        'vendor/lib64/libcamxdumpinforecorder.so',
    ): blob_fixup()
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v36.so'),
}  # fmt: skip

module = ExtractUtilsModule(
    'vantage',
    'motorola',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
    add_generated_carriersettings=True,
)

if __name__ == '__main__':
    utils = ExtractUtils.device_with_common(
        module, 'sm8845-common', module.vendor
    )
    utils.run()

    args = parse_args()
    if args.source and args.source != 'adb':
        source = args.source[0] if isinstance(args.source, list) else args.source
        info_script = path.join(lineage_scripts_dir, 'motorola', 'info.sh')
        if path.isfile(info_script):
            subprocess.run([info_script, source])
