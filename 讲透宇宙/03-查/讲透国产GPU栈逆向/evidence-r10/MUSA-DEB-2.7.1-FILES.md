# dpkg -c musa_2.7.1-0kylin3_arm64.deb (Kylin V10-SP1 2503 partner repo, arm64; Maintainer: Moore Threads; md5 452a9f7ee45918fd848c1a8c5a3bcd76), downloaded 2026-12-06
regular files: 46, symlinks: 39

## file-level diff vs installed musa 2.5.0-0kylin1 (dpkg -L musa, non-dir paths: 102; 2.7.1 non-dir paths: 85)
### only in 2.7.1 (16)
/usr/lib/aarch64-linux-gnu/dri/mtgpu_drv_video.so
/usr/lib/aarch64-linux-gnu/musa/libcapture_musa.so
/usr/lib/aarch64-linux-gnu/musa/libcapture_musa.so.1.1
/usr/lib/aarch64-linux-gnu/musa/libcapture_musa.so.1.1.1
/usr/lib/aarch64-linux-gnu/musa/libencode_musa.so
/usr/lib/aarch64-linux-gnu/musa/libencode_musa.so.1.7
/usr/lib/aarch64-linux-gnu/musa/libencode_musa.so.1.7.1
/usr/lib/aarch64-linux-gnu/musa/libMT_SPIRV-Tools.so
/usr/lib/aarch64-linux-gnu/musa/libMT_SPIRV-Tools.so.0.0.0
/usr/lib/aarch64-linux-gnu/musa/libvideo_musa.so
/usr/lib/aarch64-linux-gnu/musa/libvideo_musa.so.1.2
/usr/lib/aarch64-linux-gnu/musa/libvideo_musa.so.1.2.10
/usr/local/bin/AppEncGL
/usr/local/bin/MtCaptureDemo
/usr/local/bin/MtCaptureToEncodeDemo
/usr/local/include/musa/mtml.bc
### only in 2.5.0 (33)
/etc/OpenCL
/etc/OpenCL/vendors
/etc/vulkan
/etc/vulkan/icd.d
/usr/bin
/usr/lib
/usr/lib/aarch64-linux-gnu
/usr/lib/aarch64-linux-gnu/dri
/usr/lib/aarch64-linux-gnu/gbm
/usr/lib/aarch64-linux-gnu/musa
/usr/lib/aarch64-linux-gnu/musa/libxshmfence.a
/usr/lib/aarch64-linux-gnu/musa/libxshmfence.so
/usr/lib/aarch64-linux-gnu/musa/libxshmfence.so.1
/usr/lib/aarch64-linux-gnu/musa/libxshmfence.so.1.0.0
/usr/lib/kgc
/usr/lib/xorg
/usr/lib/xorg/modules
/usr/lib/xorg/modules/drivers
/usr/share
/usr/share/alsa
/usr/share/alsa/MooreThreads
/usr/share/alsa/MooreThreads/ucm
/usr/share/alsa/MooreThreads/ucm2
/usr/share/alsa/MooreThreads/ucm2/MooreThreads
/usr/share/alsa/MooreThreads/ucm/MooreThreadsGen1
/usr/share/alsa/MooreThreads/ucm/MooreThreadsGen2
/usr/share/alsa/MooreThreads/ucm/MooreThreadsGen3
/usr/share/alsa/ucm2
/usr/share/doc
/usr/share/doc/musa
/usr/share/drirc.d
/usr/share/X11
/usr/share/X11/xorg.conf.d
### common (69) — same path in both versions does not imply identical bytes (libVK_MT/libusc/libsrv_um/libufwriter/libOpenCL_MUSA/mtgpu_drv.so keep SONAME+versioned filename)

## full 2.7.1 listing (perm size path)
drwxr-xr-x  
drwxr-xr-x etc/ 
drwxr-xr-x etc/OpenCL/ 
drwxr-xr-x etc/OpenCL/vendors/ 
-rw-r--r-- etc/OpenCL/vendors/MT.icd 
-rw-r--r-- etc/musa.ini 
drwxr-xr-x etc/vulkan/ 
drwxr-xr-x etc/vulkan/icd.d/ 
-rw-r--r-- etc/vulkan/icd.d/musaicdconf.json 
drwxr-xr-x usr/ 
drwxr-xr-x usr/bin/ 
-rwxr-xr-x usr/bin/mthreads-gmi 
drwxr-xr-x usr/lib/ 
drwxr-xr-x usr/lib/aarch64-linux-gnu/ 
drwxr-xr-x usr/lib/aarch64-linux-gnu/dri/ 
-rwxr-xr-x usr/lib/aarch64-linux-gnu/dri/kms_swrast_musa_dri.so 
-rwxr-xr-x usr/lib/aarch64-linux-gnu/dri/mtgpu_drv_video.so 
-rwxr-xr-x usr/lib/aarch64-linux-gnu/dri/musa_dri.so 
-rwxr-xr-x usr/lib/aarch64-linux-gnu/dri/swrast_musa_dri.so 
drwxr-xr-x usr/lib/aarch64-linux-gnu/gbm/ 
drwxr-xr-x usr/lib/aarch64-linux-gnu/musa/ 
-rwxr-xr-x usr/lib/aarch64-linux-gnu/musa/libEGL.so.1.0.0 
-rwxr-xr-x usr/lib/aarch64-linux-gnu/musa/libGL.so.1.2.0 
-rwxr-xr-x usr/lib/aarch64-linux-gnu/musa/libGLESv1_CM.so.1.1.0 
-rw-r--r-- usr/lib/aarch64-linux-gnu/musa/libGLESv1_CM_MUSA_MESA.so.1.0.0 
-rwxr-xr-x usr/lib/aarch64-linux-gnu/musa/libGLESv2.so.2.0.0 
-rw-r--r-- usr/lib/aarch64-linux-gnu/musa/libGLESv2_MUSA_MESA.so.1.0.0 
-rw-r--r-- usr/lib/aarch64-linux-gnu/musa/libGL_MUSA_MESA.so.1.0.0 
-rwxr-xr-x usr/lib/aarch64-linux-gnu/musa/libMT_SPIRV-Tools.so.0.0.0 
-rw-r--r-- usr/lib/aarch64-linux-gnu/musa/libOpenCL_MUSA.so.1.0.0 
-rw-r--r-- usr/lib/aarch64-linux-gnu/musa/libVK_MT.so.1.0.0 
-rw-r--r-- usr/lib/aarch64-linux-gnu/musa/libcapture_musa.so.1.1.1 
-rw-r--r-- usr/lib/aarch64-linux-gnu/musa/libencode_musa.so.1.7.1 
-rwxr-xr-x usr/lib/aarch64-linux-gnu/musa/libepoxy.so.0.0.0 
-rwxr-xr-x usr/lib/aarch64-linux-gnu/musa/libglapi_musa.so.0.0.0 
-rw-r--r-- usr/lib/aarch64-linux-gnu/musa/libmusa_dri_support.so.1.0.0 
-rwxr-xr-x usr/lib/aarch64-linux-gnu/musa/libmusa_gbm.so.1.0.0 
-rwxr-xr-x usr/lib/aarch64-linux-gnu/musa/libmusa_mesa_wsi.so.0.0.0 
-rw-r--r-- usr/lib/aarch64-linux-gnu/musa/librogue2d_api_MUSA.so.1.0.0 
-rw-r--r-- usr/lib/aarch64-linux-gnu/musa/libsrv_um_MUSA.so.1.0.0 
-rw-r--r-- usr/lib/aarch64-linux-gnu/musa/libufwriter_MUSA.so.1.0.0 
-rw-r--r-- usr/lib/aarch64-linux-gnu/musa/libusc_MUSA.so.1.0.0 
-rw-r--r-- usr/lib/aarch64-linux-gnu/musa/libvideo_musa.so.1.2.10 
drwxr-xr-x usr/lib/kgc/ 
drwxr-xr-x usr/lib/xorg/ 
drwxr-xr-x usr/lib/xorg/modules/ 
drwxr-xr-x usr/lib/xorg/modules/drivers/ 
-rwxr-xr-x usr/lib/xorg/modules/drivers/mtgpu_drv.so 
drwxr-xr-x usr/local/ 
drwxr-xr-x usr/local/bin/ 
-rwxr-xr-x usr/local/bin/AppEncGL 
-rwxr-xr-x usr/local/bin/MtCaptureDemo 
-rwxr-xr-x usr/local/bin/MtCaptureToEncodeDemo 
drwxr-xr-x usr/local/include/ 
drwxr-xr-x usr/local/include/musa/ 
-rw-r--r-- usr/local/include/musa/mtml.bc 
drwxr-xr-x usr/share/ 
drwxr-xr-x usr/share/X11/ 
drwxr-xr-x usr/share/X11/xorg.conf.d/ 
-rw-r--r-- usr/share/X11/xorg.conf.d/10-mtgpu.conf 
drwxr-xr-x usr/share/alsa/ 
drwxr-xr-x usr/share/alsa/MooreThreads/ 
drwxr-xr-x usr/share/alsa/MooreThreads/ucm/ 
drwxr-xr-x usr/share/alsa/MooreThreads/ucm/MooreThreadsGen1/ 
-rw-r--r-- usr/share/alsa/MooreThreads/ucm/MooreThreadsGen1/HiFi.conf 
-rw-r--r-- usr/share/alsa/MooreThreads/ucm/MooreThreadsGen1/MooreThreadsGen1.conf 
drwxr-xr-x usr/share/alsa/MooreThreads/ucm/MooreThreadsGen2/ 
-rw-r--r-- usr/share/alsa/MooreThreads/ucm/MooreThreadsGen2/HiFi.conf 
-rw-r--r-- usr/share/alsa/MooreThreads/ucm/MooreThreadsGen2/MooreThreadsGen2.conf 
drwxr-xr-x usr/share/alsa/MooreThreads/ucm/MooreThreadsGen3/ 
-rw-r--r-- usr/share/alsa/MooreThreads/ucm/MooreThreadsGen3/HiFi.conf 
-rw-r--r-- usr/share/alsa/MooreThreads/ucm/MooreThreadsGen3/MooreThreadsGen3.conf 
drwxr-xr-x usr/share/alsa/MooreThreads/ucm2/ 
drwxr-xr-x usr/share/alsa/MooreThreads/ucm2/MooreThreads/ 
-rw-r--r-- usr/share/alsa/MooreThreads/ucm2/MooreThreads/HiFi.conf 
-rw-r--r-- usr/share/alsa/MooreThreads/ucm2/MooreThreads/MooreThreads.conf 
drwxr-xr-x usr/share/doc/ 
drwxr-xr-x usr/share/doc/musa/ 
-rw-r--r-- usr/share/doc/musa/License.txt 
drwxr-xr-x usr/share/drirc.d/ 
-rw-r--r-- usr/share/drirc.d/01-mtgpu_drv.conf 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/dri/musa_drv_video.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/gbm/mtgpu_gbm.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libEGL.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libEGL.so.1 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libGL.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libGL.so.1 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libGLESv1_CM.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libGLESv1_CM.so.1 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libGLESv1_CM_MUSA_MESA.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libGLESv2.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libGLESv2.so.2 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libGLESv2_MUSA_MESA.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libGL_MUSA_MESA.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libGL_MUSA_MESA.so.1 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libMT_SPIRV-Tools.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libOpenCL.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libOpenCL.so.1 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libOpenCL_MUSA.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libOpenCL_MUSA.so.1 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libVK_MT.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libVK_MT.so.1 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libcapture_musa.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libcapture_musa.so.1.1 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libencode_musa.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libencode_musa.so.1.7 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libepoxy.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libepoxy.so.0 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libglapi_musa.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libglapi_musa.so.0 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libmusa_dri_support.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libmusa_gbm.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libmusa_gbm.so.1 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libmusa_mesa_wsi.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/librogue2d_api_MUSA.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libsrv_um_MUSA.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libufwriter_MUSA.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libusc_MUSA.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libvideo_musa.so 
lrwxrwxrwx usr/lib/aarch64-linux-gnu/musa/libvideo_musa.so.1.2 
