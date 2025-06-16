#include "{{dll_name}}.h"

int nop() {}

BOOL APIENTRY DllMain(HMODULE hModule,
                      DWORD  ul_reason_for_call,
                      LPVOID lpReserved) {
    return 1;
}
