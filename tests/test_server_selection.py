import unittest
from unittest.mock import AsyncMock, patch

from cryptos.coins_async import Doge
from cryptos.electrumx_client.client import CannotConnectToAnyElectrumXServer, ElectrumXClient


class TestServerSelection(unittest.IsolatedAsyncioTestCase):
    async def test_failover_and_exhaustion(self):
        client = ElectrumXClient(use_ssl=False)
        client._servers = {name: {'t': '50001'} for name in ('first', 'second', 'third.onion')}
        with patch('random.choice', side_effect=lambda hosts: hosts[0]), \
                patch.object(client, 'wait_new_start', new_callable=AsyncMock), \
                patch.object(client, '_connect', side_effect=[OSError(), None]) as connect:
            await client.connect_to_any_server()
            self.assertEqual(connect.await_count, 2)
            self.assertEqual(client.host, 'second')
            with self.assertRaises(CannotConnectToAnyElectrumXServer):
                await client._on_connection_failure()
            with self.assertRaises(CannotConnectToAnyElectrumXServer):
                await client.connect_to_any_server()

    def test_override_is_local_to_coin(self):
        custom = Doge(client_kwargs={'server_file': 'testing.json'})
        self.assertEqual(custom.client_kwargs['server_file'], 'testing.json')
        self.assertEqual(Doge().client_kwargs['server_file'], 'doge.json')


class TestSyncDeadline(unittest.TestCase):
    def test_timeout_and_explicit_cancellation(self):
        import asyncio
        from cryptos import Bitcoin

        async def delayed(addr):
            await asyncio.sleep(0.2)
            return {'confirmed': 0, 'unconfirmed': 0}

        coin = Bitcoin(timeout=0.05)
        self.addCleanup(coin.close)
        with patch.object(coin.coin_class, 'get_balance', side_effect=delayed):
            with self.assertRaises(asyncio.TimeoutError):
                coin.get_balance('fixture')
        for error in (ConnectionError, asyncio.CancelledError):
            with patch.object(coin.coin_class, 'get_balance', side_effect=error):
                with self.assertRaises(error):
                    coin.get_balance('fixture')
