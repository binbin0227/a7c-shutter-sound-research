#include "mode.h"

#include <stddef.h>
#include <stdio.h>

/* All fields belong to this test. No operating-system or camera service is used. */
enum { DRIVE = 0x9541, SILENT = 0x9985, SINGLE = 0x5e, ON = 0x451 };

struct packet {
    unsigned id;
    int value;
    int read_error;
};

struct fixture {
    struct packet drive, silent;
    unsigned epochs[2];
    int active, missing_silent, reads;
};

static unsigned epoch(const void *context)
{
    const struct fixture *f = context;
    return f->epochs[f->reads != 0];
}

static int still_active(const void *context)
{
    const struct fixture *f = context;
    return f->active;
}

static const void *current_packet(const void *context, unsigned id)
{
    struct fixture *f = (struct fixture *)context;
    ++f->reads;
    if (id == DRIVE)
        return &f->drive;
    if (id == SILENT && !f->missing_silent)
        return &f->silent;
    return NULL;
}

static int read_i32(const void *p, unsigned id, int *value)
{
    const struct packet *packet = p;
    if (packet->id != id || packet->read_error)
        return -1;
    *value = packet->value;
    return 0;
}

static int check(const char *name, struct fixture f, unsigned expected)
{
    const struct a7c_mode_source source = {&f, epoch, still_active, current_packet, read_i32};
    unsigned actual = a7c_mode_epoch(&source);
    if (actual == expected)
        return 1;
    fprintf(stderr, "%s: expected %u, got %u\n", name, expected, actual);
    return 0;
}

int main(void)
{
    const struct fixture valid = {{DRIVE, SINGLE, 0}, {SILENT, ON, 0}, {7, 7}, 1, 0, 0};
    struct fixture f;
    int passed = check("confirmed values", valid, 7);
    f = valid; f.drive.value = 0;
    passed += check("uninitialized drive value", f, 0);
    f = valid; f.silent.value = 0;
    passed += check("silent shutter off", f, 0);
    f = valid; f.silent.read_error = 1;
    passed += check("getter failed", f, 0);
    f = valid; f.missing_silent = 1;
    passed += check("packet unavailable", f, 0);
    f = valid; f.active = 0;
    passed += check("still mode inactive", f, 0);
    f = valid; f.epochs[0] = 0;
    passed += check("unknown epoch", f, 0);
    f = valid; f.epochs[1] = 8;
    passed += check("mode changed during read", f, 0);
    const struct a7c_mode_source incomplete = {0};
    if (a7c_mode_epoch(NULL) == 0 && a7c_mode_epoch(&incomplete) == 0)
        ++passed;
    else
        fputs("missing mode provider accepted\n", stderr);
    printf("%d/9 mode checks passed\n", passed);
    return passed == 9 ? 0 : 1;
}
