#ifndef A7C_MODE_H
#define A7C_MODE_H

/* Private integration ABI, not a Sony vtable. All providers are read-only.
 * The cooperative host must keep message wrappers alive throughout a read,
 * serialize mode changes with enable/submit, and advance the nonzero epoch
 * on EVERY transition (including leave-and-return). Exhaustion closes the
 * gate until process restart; a reused epoch is forbidden. No camera provider
 * for this lifetime, epoch, or still-active predicate has been established. */
#ifdef A7C_LOOK_MODEL
struct a7c_model_act {
    unsigned value;  /* Full normalized value returned by the original ACT getter. */
    unsigned packed; /* Same object's published SET / ACT / other lanes. */
};
#endif
struct a7c_mode_source {
    const void *context;
    unsigned (*epoch)(const void *context);
    int (*still_active)(const void *context);
#ifdef A7C_LOOK_MODEL
    /* Return 0 only for a coherent copy from a live, identified, current owner.
     * Missing ownership, invalid updates or an unpinned lifetime must fail. */
    int (*copy_act)(const void *context, unsigned parameter, struct a7c_model_act *out);
#else
    const void *(*current_packet)(const void *context, unsigned parameter);
    /* Bound to the verified ILCE-7C 2.00 signed-field reader by the host.
     * Signature reconstructed from libObj consumer; return 0 means success. */
    int (*read_i32)(const void *packet, unsigned parameter, int *value);
#endif
};

/* Return the verified epoch or zero; never cache eligibility across submissions. */
unsigned a7c_mode_epoch(const struct a7c_mode_source *source);
int a7c_mode_permits(const struct a7c_mode_source *source);

#endif
