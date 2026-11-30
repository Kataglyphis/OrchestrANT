/* glibc 2.43 versions six float functions anew, so a module built in the image would need glibc 2.43, past the
 * wheels' manylinux_2_41; these hidden wrappers bind the module's calls to the versions every glibc carries. */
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
