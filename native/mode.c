#include "mode.h"

enum {
    DRIVE_MODE_ACT = 0x9541,
    SILENT_SHUTTER_MODE_ACT = 0x9985,
    DRIVE_MODE_SINGLE = 0x5e,
    SILENT_SHUTTER_ON = 0x451
};

static int field_matches(const struct a7c_mode_source *source, unsigned id, int expected)
{
#ifdef A7C_LOOK_MODEL
    struct a7c_model_act act = {0};
    if (source->copy_act(source->context, id, &act) != 0)
        return 0;
    /* CmnModelSettingValueInt writes the full integer and its marked ACT byte.
     * The freshly constructed DRIVE_MODE value is also zero (single). */
    unsigned normalized;
    if (id == DRIVE_MODE_ACT && expected == DRIVE_MODE_SINGLE)
        normalized = 0;
    else if (id == SILENT_SHUTTER_MODE_ACT && expected == SILENT_SHUTTER_ON)
        normalized = 2;
    else
        return 0;
    return act.value == normalized && ((act.packed >> 8) & 0xff) == (0x80u | normalized);
#else
    const void *packet = source->current_packet(source->context, id);
    int value = -1;
    return packet && source->read_i32(packet, id, &value) == 0 && value == expected;
#endif
}

unsigned a7c_mode_epoch(const struct a7c_mode_source *source)
{
    if (!source || !source->epoch || !source->still_active)
        return 0;
#ifdef A7C_LOOK_MODEL
    if (!source->copy_act)
#else
    if (!source->current_packet || !source->read_i32)
#endif
        return 0;
    unsigned first = source->epoch(source->context);
    if (!first || source->still_active(source->context) != 1 ||
        !field_matches(source, DRIVE_MODE_ACT, DRIVE_MODE_SINGLE) ||
        !field_matches(source, SILENT_SHUTTER_MODE_ACT, SILENT_SHUTTER_ON))
        return 0;
    return source->epoch(source->context) == first ? first : 0;
}

int a7c_mode_permits(const struct a7c_mode_source *source)
{
    return a7c_mode_epoch(source) != 0;
}
