// glibc's new float-math versions would lift the module past manylinux_2_41; src/glibc_compat.c pins the old ones.
fn main() {
    println!("cargo:rerun-if-changed=src/glibc_compat.c");
    let os = std::env::var("CARGO_CFG_TARGET_OS").unwrap_or_default();
    let env = std::env::var("CARGO_CFG_TARGET_ENV").unwrap_or_default();
    if os == "linux" && env == "gnu" {
        cc::Build::new()
            .file("src/glibc_compat.c")
            .cargo_metadata(false)
            .compile("oxidant_glibc_compat");
        // A static archive's object joins the link only when referenced, and the calls come from tract's objects.
        println!("cargo:rustc-link-arg=-Wl,--whole-archive");
        println!(
            "cargo:rustc-link-arg={}/liboxidant_glibc_compat.a",
            std::env::var("OUT_DIR").unwrap_or_default()
        );
        println!("cargo:rustc-link-arg=-Wl,--no-whole-archive");
        // The ORT this module loads is the chain wheel's beside it; the RUNPATH says so to ld.so and the hub's census.
        println!("cargo:rustc-cdylib-link-arg=-Wl,-rpath,$ORIGIN/../onnxruntime/capi");
    }
}
