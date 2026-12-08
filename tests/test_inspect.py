import unittest
from unittest.mock import patch

from cryptos import Bitcoin
from cryptos.coins_async import Bitcoin as AsyncBitcoin


class TestInspect(unittest.TestCase):
    def test_testnet_witness_and_legacy_outputs(self):
        txid = '01' * 32
        previous = {'outs': [{'script': '0014' + '11' * 20, 'value': 50000}]}
        tx = {
            'ins': [{'tx_hash': txid, 'tx_pos': 0}],
            'outs': [
                {'script': '0014444a4069b4c69591596085389bc6dc8f99646a6e', 'value': 40000},
                {'script': '76a914' + '00' * 20 + '88ac', 'value': 9000},
            ],
        }
        coin = Bitcoin(testnet=True)
        self.addCleanup(coin.close)
        with patch.object(AsyncBitcoin, 'get_tx', return_value=previous) as get_tx:
            result = coin.inspect(tx)

        get_tx.assert_awaited_once_with(txid)
        self.assertEqual(result, {
            'ins': {'tb1qzyg3zyg3zyg3zyg3zyg3zyg3zyg3zyg3apj6d3': 50000},
            'outs': [
                {'address': 'tb1qg39yq6d5c62ezktqs5ufh3ku37vkg6nwk46cuc', 'value': 40000},
                {'address': 'mfWxJ45yp2SFn7UciZyNpvDKrzbhyfKrY8', 'value': 9000},
            ],
            'fee': 1000,
        })
