import unittest
from unittest.mock import patch
from copy import deepcopy

from cryptos import Bitcoin


class TestTransactionBuilders(unittest.TestCase):
    def test_retry_with_same_inputs_and_outputs(self):
        coin = Bitcoin(testnet=True)
        self.addCleanup(coin.close)
        sender = 'mfWxJ45yp2SFn7UciZyNpvDKrzbhyfKrY8'
        recipient = 'tb1qg39yq6d5c62ezktqs5ufh3ku37vkg6nwk46cuc'
        inputs = [{'output': '11' * 32 + ':1', 'value': 10000, 'address': sender}]
        outputs = [{'address': recipient, 'value': 8000}]
        original = deepcopy((inputs, outputs))

        with self.assertRaisesRegex(Exception, 'Not enough money'):
            coin.mktx_with_change(inputs, outputs, fee=3000)
        self.assertEqual((inputs, outputs), original)

        payment = {'script': coin.addrtoscript(recipient), 'value': 8000}
        change = {'script': coin.addrtoscript(sender), 'value': 1000}
        self.assertEqual(coin.mktx_with_change(inputs, outputs, fee=1000)['outs'], [payment, change])
        self.assertEqual(coin.mktx_with_change(inputs, outputs, fee=2000)['outs'], [payment])
        self.assertEqual(coin.mktx(inputs, outputs)['outs'], [payment])
        self.assertEqual((inputs, outputs), original)

    def test_preparemultitx_change_address(self):
        coin = Bitcoin(testnet=True)
        self.addCleanup(coin.close)
        sender = 'mfWxJ45yp2SFn7UciZyNpvDKrzbhyfKrY8'
        recipient = 'tb1qg39yq6d5c62ezktqs5ufh3ku37vkg6nwk46cuc'
        inputs = [{'tx_hash': '11' * 32, 'tx_pos': 0, 'value': 10000, 'address': sender}]
        with patch.object(coin.coin_class, 'unspent', return_value=inputs):
            for change in (None, 'tb1qzyg3zyg3zyg3zyg3zyg3zyg3zyg3zyg3apj6d3'):
                tx = coin.preparemultitx(sender, [{'address': recipient, 'value': 8000}],
                                         change_addr=change, fee=1000)
                self.assertEqual(tx['outs'][-1], {'script': coin.addrtoscript(change or sender),
                                                 'value': 1000})


class TestCoinParity(unittest.IsolatedAsyncioTestCase):
    async def test_builders_and_block_headers(self):
        from cryptos.coins_async import Bitcoin as AsyncBitcoin

        sync = Bitcoin(testnet=True)
        self.addCleanup(sync.close)
        coin = AsyncBitcoin(testnet=True)
        self.addAsyncCleanup(coin.close)
        inputs = ['01' * 32 + ':2']
        outputs = [{'script': '51', 'value': 1234}]
        options = {'sequence': 123, 'locktime': 456}
        self.assertEqual(sync.mktx(inputs, outputs, **options), coin.mktx(inputs, outputs, **options))

        async def header(height):
            return {'height': height}

        with patch.object(AsyncBitcoin, 'block_header', side_effect=header):
            headers = [item async for item in coin.block_headers(2, 1)]
            self.assertEqual(sync.block_headers(2, 1), headers)
            self.assertEqual(headers, [{'height': 2}, {'height': 1}])

        with patch.object(AsyncBitcoin, 'raw_block_header', side_effect=ConnectionError('offline')):
            with self.assertRaisesRegex(ConnectionError, 'offline'):
                await coin.raw_block_header(1)
            with self.assertRaisesRegex(ConnectionError, 'offline'):
                sync.raw_block_header(1)
