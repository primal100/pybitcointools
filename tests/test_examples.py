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
