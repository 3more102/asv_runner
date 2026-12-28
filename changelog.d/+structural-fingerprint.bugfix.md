Preserve logical newlines and block structure when computing the optional token
fingerprint; equivalent indentation styles and comments remain normalized. Token
fingerprints in `code_fingerprint()` and `version_alts` from earlier releases may
change, because the old hash could conflate different benchmark behaviors. Recompute
alternate identities from available benchmark sources rather than accepting the old
hash as an equivalent identity. The primary source SHA-256 `version`, including
explicit user versions, is unchanged; history keyed by those primary versions needs
no migration.
