# Unreleased

This release requires Python 3.10 or newer. The package name is `cryptos`.

- Transaction inspection now displays SegWit input and output addresses. Thanks to @gberdyshev (#63).
- Message verification accepts a public key or a legacy public-key-hash address. Thanks to @duckki (#68).
- BIP32 public derivation honors the supplied network and wallet prefixes. Thanks to @nicolas3355 for the testnet case (#60).
- SHA-256 hex encoding is faster for text and binary inputs. Thanks to @TrainerRed151 (#67).
- Transaction builders preserve caller-owned inputs and outputs across retries. Wallet signing uses the key for each input, and synchronous multi-recipient payments honor the change address.
- Synchronous coin instances honor the supplied timeout. Electrum server overrides are isolated per instance and exhausted lists raise a connection error.
- The installed commands include `cryptotool`. The `cryptosend` command handles interactive and automatic confirmation.
- The README includes offline examples for additional BIP44 accounts and unsigned sweeps.
