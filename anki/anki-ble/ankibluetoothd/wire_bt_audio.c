#define _GNU_SOURCE
#include <alsa/asoundlib.h>
#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/types.h>
#include <sys/un.h>
#include <unistd.h>

static const char* kPcmPath = "/tmp/wire-bt-pcm.sock";
static const char* kRoutePath = "/tmp/wire-bt-route";
static const uint32_t kPcmMagic = 0x4d435057;

static int sSock = -1;
static unsigned int sRate = 0;
static unsigned int sChannels = 0;

typedef snd_pcm_sframes_t (*WriteiFn)(snd_pcm_t*, const void*, snd_pcm_uframes_t);

static int RouteOn(void) {
  int fd = open(kRoutePath, O_RDONLY);
  if (fd < 0) {
    return 0;
  }
  char buf[4] = {0};
  ssize_t n = read(fd, buf, sizeof(buf) - 1);
  close(fd);
  return n > 0 && buf[0] == '1';
}

static void CloseSock(void) {
  if (sSock >= 0) {
    close(sSock);
    sSock = -1;
  }
}

static int EnsureSock(snd_pcm_t* pcm) {
  snd_pcm_hw_params_t* params = NULL;
  unsigned int rate = 0;
  unsigned int channels = 0;
  int dir = 0;
  if (snd_pcm_hw_params_malloc(&params) < 0) {
    return -1;
  }
  if (snd_pcm_hw_params_current(pcm, params) < 0) {
    snd_pcm_hw_params_free(params);
    return -1;
  }
  snd_pcm_hw_params_get_rate(params, &rate, &dir);
  snd_pcm_hw_params_get_channels(params, &channels);
  snd_pcm_hw_params_free(params);
  if (rate == 0 || channels == 0) {
    return -1;
  }
  if (sSock >= 0 && rate == sRate && channels == sChannels) {
    return 0;
  }
  CloseSock();
  int fd = socket(AF_UNIX, SOCK_STREAM, 0);
  if (fd < 0) {
    return -1;
  }
  struct sockaddr_un addr;
  memset(&addr, 0, sizeof(addr));
  addr.sun_family = AF_UNIX;
  strncpy(addr.sun_path, kPcmPath, sizeof(addr.sun_path) - 1);
  if (connect(fd, (struct sockaddr*) &addr, sizeof(addr)) < 0) {
    close(fd);
    return -1;
  }
  int sndbuf = 8192;
  setsockopt(fd, SOL_SOCKET, SO_SNDBUF, &sndbuf, sizeof(sndbuf));
  uint32_t magic = kPcmMagic;
  uint32_t rate32 = rate;
  uint16_t channels16 = (uint16_t) channels;
  uint16_t bits = 16;
  if (write(fd, &magic, 4) != 4 ||
      write(fd, &rate32, 4) != 4 ||
      write(fd, &channels16, 2) != 2 ||
      write(fd, &bits, 2) != 2) {
    close(fd);
    return -1;
  }
  sSock = fd;
  sRate = rate;
  sChannels = channels;
  return 0;
}

snd_pcm_sframes_t snd_pcm_writei(snd_pcm_t* pcm, const void* buffer, snd_pcm_uframes_t size) {
  static WriteiFn real_writei = NULL;
  if (!real_writei) {
    real_writei = (WriteiFn) dlsym(RTLD_NEXT, "snd_pcm_writei");
  }
  if (RouteOn() && EnsureSock(pcm) == 0 && sChannels > 0) {
    size_t bytes = (size_t) size * sChannels * sizeof(int16_t);
    const uint8_t* in = (const uint8_t*) buffer;
    size_t sent = 0;
    while (sent < bytes) {
      ssize_t n = write(sSock, in + sent, bytes - sent);
      if (n <= 0) {
        CloseSock();
        break;
      }
      sent += (size_t) n;
    }
    if (sent == bytes) {
      return (snd_pcm_sframes_t) size;
    }
  } else if (!RouteOn()) {
    CloseSock();
  }
  if (!real_writei) {
    return -ENOSYS;
  }
  return real_writei(pcm, buffer, size);
}
