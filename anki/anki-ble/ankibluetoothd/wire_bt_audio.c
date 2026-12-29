#define _GNU_SOURCE
#include <alsa/asoundlib.h>
#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/types.h>
#include <sys/un.h>
#include <time.h>
#include <unistd.h>

static const char* kPcmPath = "/tmp/wire-bt-pcm.sock";
static const char* kRoutePath = "/tmp/wire-bt-route";
static const uint32_t kPcmMagic = 0x4d435057;
/* vic-anim's audio engine calls this. A stalled Bluetooth bridge must never
 * hold that thread, or the wake word and the face freeze. */
static const int kSendTimeoutMs = 250;
static const uint64_t kRetryUs = 1000000;

static int sSock = -1;
static unsigned int sRate = 0;
static unsigned int sChannels = 0;
static uint64_t sRetryAt = 0;
static uint64_t sDropUntil = 0;

typedef snd_pcm_sframes_t (*WriteiFn)(snd_pcm_t*, const void*, snd_pcm_uframes_t);

static uint64_t NowUs(void) {
  struct timespec ts;
  clock_gettime(CLOCK_MONOTONIC, &ts);
  return (uint64_t) ts.tv_sec * 1000000ull + (uint64_t) ts.tv_nsec / 1000ull;
}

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

static int SendBounded(int fd, const void* buffer, size_t bytes) {
  const uint8_t* in = (const uint8_t*) buffer;
  size_t sent = 0;
  uint64_t deadline = NowUs() + (uint64_t) kSendTimeoutMs * 1000ull;
  while (sent < bytes) {
    ssize_t n = send(fd, in + sent, bytes - sent, MSG_DONTWAIT | MSG_NOSIGNAL);
    if (n > 0) {
      sent += (size_t) n;
      deadline = NowUs() + (uint64_t) kSendTimeoutMs * 1000ull;
      continue;
    }
    if (n < 0 && errno == EINTR) {
      continue;
    }
    if (n == 0 || (errno != EAGAIN && errno != EWOULDBLOCK)) {
      return -1;
    }
    uint64_t now = NowUs();
    if (now >= deadline) {
      return -1;
    }
    struct pollfd pfd;
    pfd.fd = fd;
    pfd.events = POLLOUT;
    pfd.revents = 0;
    int wait_ms = (int) ((deadline - now + 999) / 1000);
    int ready = poll(&pfd, 1, wait_ms);
    if (ready < 0 && errno != EINTR) {
      return -1;
    }
    if (ready > 0 && (pfd.revents & (POLLERR | POLLHUP | POLLNVAL))) {
      return -1;
    }
  }
  return 0;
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
  sRate = rate;
  sChannels = channels;
  if (NowUs() < sRetryAt) {
    return -1;
  }
  int fd = socket(AF_UNIX, SOCK_STREAM | SOCK_NONBLOCK | SOCK_CLOEXEC, 0);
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
  struct {
    uint32_t magic;
    uint32_t rate;
    uint16_t channels;
    uint16_t bits;
  } header = {kPcmMagic, rate, (uint16_t) channels, 16};
  if (SendBounded(fd, &header, sizeof(header)) != 0) {
    close(fd);
    return -1;
  }
  sSock = fd;
  return 0;
}

/* Consume frames in real time without sound while the bridge is unavailable. */
static void DropPaced(snd_pcm_uframes_t frames) {
  uint64_t now = NowUs();
  if (sDropUntil < now) {
    sDropUntil = now;
  }
  sDropUntil += (uint64_t) frames * 1000000ull / sRate;
  uint64_t wait = sDropUntil - now;
  if (wait > 0) {
    usleep((useconds_t) wait);
  }
}

snd_pcm_sframes_t snd_pcm_writei(snd_pcm_t* pcm, const void* buffer, snd_pcm_uframes_t size) {
  static WriteiFn real_writei = NULL;
  if (!real_writei) {
    real_writei = (WriteiFn) dlsym(RTLD_NEXT, "snd_pcm_writei");
  }
  if (RouteOn()) {
    if (sSock < 0) {
      sRate = 0;
    }
    if (EnsureSock(pcm) == 0 && sChannels > 0) {
      size_t bytes = (size_t) size * sChannels * sizeof(int16_t);
      if (SendBounded(sSock, buffer, bytes) == 0) {
        sDropUntil = 0;
        return (snd_pcm_sframes_t) size;
      }
      CloseSock();
      sRetryAt = NowUs() + kRetryUs;
    } else if (sRate > 0 && NowUs() >= sRetryAt) {
      sRetryAt = NowUs() + kRetryUs;
    }
    if (sRate > 0) {
      DropPaced(size);
      return (snd_pcm_sframes_t) size;
    }
  } else {
    CloseSock();
    sRetryAt = 0;
    sDropUntil = 0;
  }
  if (!real_writei) {
    return -ENOSYS;
  }
  return real_writei(pcm, buffer, size);
}
