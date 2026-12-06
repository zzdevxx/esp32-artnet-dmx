#include <cassert>
#include <cstddef>
#include <cstdint>

static bool validateArtDmxLength(uint16_t length, size_t availablePayload) {
  return length >= 2 && length <= 512 && length <= availablePayload && (length % 2) == 0;
}

int main() {
  assert(validateArtDmxLength(2, 2));
  assert(validateArtDmxLength(512, 512));
  assert(!validateArtDmxLength(1, 1));
  assert(!validateArtDmxLength(514, 514));
  assert(!validateArtDmxLength(4, 3));
  assert(!validateArtDmxLength(3, 3));
}
