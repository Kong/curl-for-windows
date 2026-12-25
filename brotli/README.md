# brotli (vendored)

Source: [google/brotli](https://github.com/google/brotli) v1.2.1 release archive (`c/`
directory; export-ignored files such as `dictionary.bin*` and `c/fuzz` are not present).

Local changes compared to upstream v1.2.1:

- `c/enc/bit_cost_inc.h`, `c/enc/block_splitter_inc.h`, `c/enc/encode.c`,
  `c/enc/literal_cost.c`: function-local `static const double` constants are
  declared `const double` instead. MSVC ARM64 in C mode rejects them with
  `error C2099: initializer is not a constant`.
- `brotli.gyp`: sources list extended with the files added in 1.2.1.
