#include "{{dll_name}}.h"

void write_to_file(char *str) {
    HANDLE hFile = CreateFileA(OUTPUT_FILE, FILE_APPEND_DATA, FILE_SHARE_READ, NULL, OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
    if (hFile == INVALID_HANDLE_VALUE)
        return; // Handle error if needed
    // Write to the string to the file
    WriteFile(hFile, str, strlen(str), NULL, NULL);
    CloseHandle(hFile);
}

{% for i, entrypoint in entrypoints %}
int func{{i}}() {
    write_to_file("{{dll_name}}.{{entrypoint}}\n");
}
{% endfor %}

BOOL APIENTRY DllMain(HMODULE hModule,
                      DWORD  fdwReason,
                      LPVOID lpReserved) {
    switch (fdwReason) {
        case DLL_PROCESS_ATTACH:
            write_to_file("{{dll_name}}.DllMain\n");
            // Initialization code here
            break;
        case DLL_THREAD_ATTACH:
            // Thread-specific initialization code here
            break;
        case DLL_THREAD_DETACH:
            // Thread-specific cleanup code here
            break;
        case DLL_PROCESS_DETACH:
            // Cleanup code here
            break;
    }
    return 1;
}
