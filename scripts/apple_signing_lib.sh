#!/usr/bin/env bash
# Helpers for scripts/apple-keychain.sh. They hold no credential and contact
# nobody, so tests can run them without a signing identity. Keep this file
# compatible with the bash 3.2 that macOS ships.
#
# Secret encoding contract (docs/APPLE-SIGNING.md):
#   APPLE_CERTIFICATE_P12  Base64 of the binary .p12 file.
#   APPLE_API_KEY_P8       Base64 of the .p8 file, or the PEM text itself.
# Anything else is refused before a keychain exists or Apple is contacted.

# Messages name the secret and the expected form. They never include a value.
signing_refuse() {
    echo "$1" >&2
    return 1
}

# decode_p12 VALUE OUTPUT
decode_p12() {
    printf '%s' "$1" | base64 -D > "$2" 2>/dev/null ||
        signing_refuse 'APPLE_CERTIFICATE_P12 must be Base64 of the .p12 file.' || return 1
    # A PKCS#12 file is a DER SEQUENCE: its first byte is 0x30.
    [[ $(od -An -tx1 -N1 "$2" | tr -d '[:space:]') == 30 ]] ||
        signing_refuse 'APPLE_CERTIFICATE_P12 did not decode to a .p12 file. Store Base64 of the binary file.'
}

# decode_p8 VALUE OUTPUT
decode_p8() {
    local begin='-----BEGIN PRIVATE KEY-----' end='-----END PRIVATE KEY-----'
    if [[ $1 == "$begin"* ]]; then
        # A raw PEM key. Decoding it as Base64 would only produce garbage.
        # Write it unchanged, ending the last line if the secret did not.
        if [[ $1 == *$'\n' ]]; then printf '%s' "$1" > "$2"; else printf '%s\n' "$1" > "$2"; fi
    else
        printf '%s' "$1" | base64 -D > "$2" 2>/dev/null ||
            signing_refuse 'APPLE_API_KEY_P8 must be the .p8 PEM text or Base64 of that file.' || return 1
    fi
    # Require the two PEM boundary lines, in order. Line endings may be CRLF.
    tr -d '\r' < "$2" | awk -v first="$begin" -v last="$end" '
        $0 == first && !opened { opened = NR }
        $0 == last && opened && NR > opened + 1 { closed = 1 }
        END { exit !closed }' ||
        signing_refuse 'APPLE_API_KEY_P8 is not a PEM private key. Store the .p8 text or Base64 of that file.' ||
        return 1
    # The text between the two lines must also parse as a private key.
    openssl pkey -in "$2" -noout >/dev/null 2>&1 ||
        signing_refuse 'APPLE_API_KEY_P8 has the PEM lines but does not hold a private key.'
}

# The user's keychain search list, one path per line.
keychain_search_list() {
    security list-keychains -d user | sed -e 's/^[[:space:]]*"//' -e 's/"[[:space:]]*$//' -e '/^[[:space:]]*$/d'
}

# keychain_search_list_prepend KEYCHAIN SAVED
# Put KEYCHAIN first and keep every existing entry, recording the previous
# list in SAVED so that keychain_search_list_restore can put it back.
keychain_search_list_prepend() {
    local entry entries
    entries=("$1")
    keychain_search_list > "$2"
    while IFS= read -r entry; do
        [[ $entry == "$1" ]] || entries+=("$entry")
    done < "$2"
    security list-keychains -d user -s "${entries[@]}"
}

# keychain_search_list_restore SAVED
keychain_search_list_restore() {
    local entry entries
    entries=()
    [[ -f $1 ]] || return 0
    while IFS= read -r entry; do
        entries+=("$entry")
    done < "$1"
    # ${array[@]+...} keeps bash 3.2 from treating an empty list as unset.
    security list-keychains -d user -s ${entries[@]+"${entries[@]}"}
}
