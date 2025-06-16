from pathlib import Path

def generate_pmc_file(target):
    # Generated using Procmon v3.96
    with open(Path(__file__).parent / 'procmon_template.pmc', 'rb') as f:
        data = f.read()

    # This is hardcoded in the enclosed above PMC template file
    original = 'XXXXXXXXXXXXXXXXXXXXXX'
    payload = target.name

    original_enc = bytes(original, 'utf-16le')
    payload_enc = bytes(payload, 'utf-16le')

    original_len = len(original_enc)
    payload_len = len(payload_enc)

    # Replace placeholder with new payload
    result = data.replace(original_enc, payload_enc)

    # Replace bytes containing lengths
    result = result[:0x624] + (0x82 + payload_len).to_bytes(1, 'little') + result[0x625:]
    result = result[:0x630] + (0x5A + payload_len).to_bytes(1, 'little') + result[0x631:]
    result = result[:0x65A] + (0x02 + payload_len).to_bytes(1, 'little') + result[0x65B:]

    with open(str(target) + '.pmc', 'wb') as w:
        w.write(result)

if __name__ == "__main__":
    # Hardcoded list of targets, can be obtained by running the following on the target Windows machine:
    generate_pmc_file('vlc.exe')
