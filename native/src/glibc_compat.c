/* glibc 2.43's new float-math versions would lift the module past manylinux_2_41: these bind the baseline ones. */
#if defined(__x86_64__)
#define COMPAT "GLIBC_2.2.5"
#elif defined(__aarch64__)
#define COMPAT "GLIBC_2.17"
#elif defined(__riscv) && __riscv_xlen == 64
#define COMPAT "GLIBC_2.27"
#else
#error "no glibc baseline version known for this architecture"
#endif

#define OXIDANT_COMPAT(name)                                                       \
    float oxidant_compat_##name(float);                                            \
    __asm__(".symver oxidant_compat_" #name "," #name "@" COMPAT);                \
    __attribute__((visibility("hidden"))) float name(float x) { return oxidant_compat_##name(x); }

OXIDANT_COMPAT(acosf)
OXIDANT_COMPAT(asinf)
OXIDANT_COMPAT(coshf)
OXIDANT_COMPAT(sinhf)
OXIDANT_COMPAT(acoshf)
OXIDANT_COMPAT(log10f)
