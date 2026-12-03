#ifndef A7C_RESIDENT_H
#define A7C_RESIDENT_H

#define A7C_EXPORT __attribute__((visibility("default")))
#ifdef A7C_INTEGRATION
#define INPUT_API __attribute__((visibility("hidden")))
#else
#define INPUT_API A7C_EXPORT
#endif

struct a7c_clip {
    const unsigned char *data;
    unsigned int size;
};

/* One serialized control thread owns these calls. The stock input callback is concurrent.
 * The host supplies an already initialized InfraInput object from this process.
 * attach returns 1 when ready, 0 on failure. Either result pins this image for the session. */
INPUT_API int a7c_resident_attach(void *input);
/* Call at a verified input-delivery boundary, with a fresh, valid mode reading.
 * initial_down: 0 released, 1 held, anything else unknown. */
INPUT_API int a7c_resident_enable(int silent_single, int ordered, int initial_down);
INPUT_API void a7c_resident_disable(void);
/* Consume at most one custom-tone request on the control thread. Call disable on mode
 * loss, before submission on an invalid snapshot, or if the playback sink fails.
 * The host owns submission and completion of any already-started playback. */
#ifdef A7C_INTEGRATION
void a7c_input_sample(struct a7c_clip *out);
int a7c_input_claim(void);
void a7c_input_finished(void);
#else
A7C_EXPORT int a7c_resident_take(int silent_single, int ordered, struct a7c_clip *out);
#endif
#endif
