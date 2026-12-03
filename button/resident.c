#include "resident.h"
#include <stdint.h>

struct key_event { uint32_t words[6]; };
struct binding { uint32_t key, event, flags; };
typedef void (*observer)(int, const struct key_event *);

/* Named exports in the ILCE-7C 2.00 libObj.so. The first parameter is C++ this. */
extern _Bool stock_subscribe(void *, int *, observer)
    __asm__("_ZN10InfraInput11SetCallbackEPiPFviP16_InfraInputEventE");
extern _Bool stock_bind(void *, int, struct binding *, int)
    __asm__("_ZN10InfraInput15SetEventKeyListEiP18_InfraInputKeyListi");

_Static_assert(sizeof(void *) == 4 && sizeof(int) == 4, "requires 32-bit target");
_Static_assert(sizeof(struct key_event) == 24 && sizeof(struct binding) == 12, "input ABI");
_Static_assert(__atomic_always_lock_free(4, 0), "callback requires lock-free 32-bit atomics");
enum { S2 = 0x15010030, HELD = 1, ONE_REQUEST = 2, COUNT_MASK = 14, GENERATION = 16, LIMIT = 4 };
static struct binding s2_binding = {0xa7, S2, 0x7ffffffe};
static int subscribed_handle;
static int attempted, ready;
static uint32_t generation;
/* Zero is disabled. Generation + pending count + held bit change in one atomic operation. */
static uint32_t state;
static const unsigned char short_sound[] = {
#include "a7c_sound_bytes.inc"
};
_Static_assert(sizeof(short_sound) > 0 && sizeof(short_sound) % 32 == 0, "expected whole audio blocks");

static void input_event(int handle, const struct key_event *event)
{
    uint32_t old = __atomic_load_n(&state, __ATOMIC_ACQUIRE);
    if (!old || !event || handle != subscribed_handle || event->words[0] != S2)
        return;
    uint32_t down = event->words[2];
    if (down > 1)
        return;
    uint32_t session = old & ~(GENERATION - 1u);
    while ((old & ~(GENERATION - 1u)) == session) {
        if ((old & HELD) == down)
            return;
        uint32_t next = old & ~HELD;
        if (down) {
#ifdef A7C_INTEGRATION
            /* One pending or playing sound. Record held even when this edge is discarded. */
            next = old | HELD;
            if (!(old & COUNT_MASK))
                next |= ONE_REQUEST;
#else
            /* On overflow abandon this session rather than deliver an old backlog. */
            next = (old & COUNT_MASK) == LIMIT * ONE_REQUEST ? 0 : old + ONE_REQUEST + HELD;
#endif
        }
        if (__atomic_compare_exchange_n(&state, &old, next, 0, __ATOMIC_ACQ_REL, __ATOMIC_ACQUIRE)) {
#ifdef A7C_LOOK_PLAYBACK
            extern void a7c_playback_signal(void);
            if (down && !(old & COUNT_MASK))
                a7c_playback_signal();
#endif
            return;
        }
    }
}

int a7c_resident_attach(void *input)
{
    if (attempted)
        return ready;
    attempted = 1;
    if (!input || !stock_subscribe(input, &subscribed_handle, input_event))
        return 0;
    /* A partially successful subscription may still call us; retain all storage, closed. */
    ready = stock_bind(input, subscribed_handle, &s2_binding, 1);
    return ready;
}

void a7c_resident_disable(void)
{
    __atomic_store_n(&state, 0, __ATOMIC_RELEASE);
}

int a7c_resident_enable(int silent_single, int ordered, int initial_down)
{
    if (!ready || silent_single != 1 || ordered != 1) {
        a7c_resident_disable();
        return 0;
    }
    if (__atomic_load_n(&state, __ATOMIC_ACQUIRE))
        return 1;
    if (generation == UINT32_MAX / GENERATION)
        return 0;
    ++generation;
    __atomic_store_n(&state, generation * GENERATION + (initial_down != 0), __ATOMIC_RELEASE);
    return 1;
}

#ifdef A7C_INTEGRATION
enum { PLAYING = 4 };

void a7c_input_sample(struct a7c_clip *out)
{
    out->data = short_sound;
    out->size = sizeof(short_sound);
}

int a7c_input_claim(void)
{
    uint32_t old = __atomic_load_n(&state, __ATOMIC_ACQUIRE);
    while (old & ONE_REQUEST) {
        if (__atomic_compare_exchange_n(&state, &old, (old & ~ONE_REQUEST) | PLAYING,
                                        0, __ATOMIC_ACQ_REL, __ATOMIC_ACQUIRE))
            return 1;
    }
    return 0;
}

void a7c_input_finished(void)
{
    __atomic_fetch_and(&state, ~(uint32_t)PLAYING, __ATOMIC_ACQ_REL);
}
#else
int a7c_resident_take(int silent_single, int ordered, struct a7c_clip *out)
{
    if (!out)
        return 0;
    out->data = 0;
    out->size = 0;
    if (silent_single != 1 || ordered != 1) {
        a7c_resident_disable();
        return 0;
    }
    uint32_t old = __atomic_load_n(&state, __ATOMIC_ACQUIRE);
    while (old & COUNT_MASK) {
        if (__atomic_compare_exchange_n(&state, &old, old - ONE_REQUEST, 0,
                                        __ATOMIC_ACQ_REL, __ATOMIC_ACQUIRE)) {
            out->data = short_sound;
            out->size = sizeof(short_sound);
            return 1;
        }
    }
    return 0;
}
#endif

#ifdef A7C_HOST_READ
int a7c_resident_input_handle(int *handle)
{
    if (!ready)
        return 0;
    *handle = subscribed_handle;
    return 1;
}
#endif
