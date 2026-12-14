import unittest

from cryptos import Bitcoin, HDWallet, from_bip39_seed


class TestExamples(unittest.TestCase):
    def test_bip44_accounts(self):
        words = 'abandon ' * 11 + 'about'
        expected = [
            ('xpub6BosfCnifzxcFwrSzQiqu2DBVTshkCXacvNsWGYJVVhhawA7d4R5WSWGFNbi8Aw6ZRc1brxMyWMzG3DSSSSoekkudhUd9yLb6qx39T9nMdj',
             '1LqBGSKuX5yYUonjxT5qGfpUsXKYYWeabA'),
            ('xpub6BosfCnifzxcJJ1wYuntGJfF2zPJkDeG9ELNHcKNjezuea4tumswN9sH1psMdSVqCMoJC21Bv8usSeqSP4Sp1tLzW7aY59fGn9GCYzx5UTo',
             '15qucUWKf95Fo58FdCBhUTSAtsm22HHE2Q'),
        ]
        for account, pair in enumerate(expected):
            path = f"m/44'/0'/{account}'"
            store = from_bip39_seed(words, '', path, Bitcoin())
            self.assertEqual((store.xpub, HDWallet(store).new_receiving_address()), pair)

    def test_unsigned_sweep(self):
        coin = Bitcoin(testnet=True)
        inputs = [{'tx_hash': '11' * 32, 'tx_pos': 0, 'value': 3000},
                  {'tx_hash': '22' * 32, 'tx_pos': 1, 'value': 5000}]
        recipient = 'tb1qg39yq6d5c62ezktqs5ufh3ku37vkg6nwk46cuc'

        def sweep(fee):
            amount = sum(item['value'] for item in inputs) - fee
            if amount <= 0:
                raise ValueError('Inputs must exceed the fee')
            return coin.mktx(inputs, [{'address': recipient, 'value': amount}])

        tx = sweep(1000)
        self.assertEqual([i['tx_hash'] for i in tx['ins']], [i['tx_hash'] for i in inputs])
        self.assertEqual(tx['outs'], [{'script': coin.addrtoscript(recipient), 'value': 7000}])
        with self.assertRaises(ValueError):
            sweep(8000)
