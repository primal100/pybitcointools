import unittest
from unittest.mock import AsyncMock, patch

from crypto_scripts import cryptosend


class TestConfirmation(unittest.TestCase):
    @patch('builtins.print')
    @patch.object(cryptosend, 'serialize', return_value='fixture')
    def test_confirm_cancel_and_yes(self, serialize, output):
        for flags, accepted, expected in [([], False, 0), ([], True, 1), (['--yes'], False, 1)]:
            with self.subTest(flags=flags, accepted=accepted):
                argv = ['cryptosend', 'sender', 'recipient', '1000', '-p', 'fixture', *flags]
                with patch('sys.argv', argv), patch.object(cryptosend, 'get_coin', spec=True) as factory, \
                        patch.object(cryptosend, 'get_confirmation', return_value=accepted) as confirm:
                    coin = factory.return_value
                    coin.preparetx = AsyncMock(return_value={})
                    coin.is_native_segwit.return_value = True
                    coin.privtosegwitaddress.return_value = 'sender'
                    coin.pushtx = AsyncMock()
                    cryptosend.main()
                    self.assertEqual(confirm.await_count, 0 if flags else 1)
                    self.assertEqual(coin.pushtx.await_count, expected)
                    if expected:
                        coin.pushtx.assert_awaited_once_with(coin.signall.return_value)
