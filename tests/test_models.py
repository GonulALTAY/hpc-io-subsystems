import unittest,tempfile
from pathlib import Path
import numpy as np
from io_labs import basic_io as b,storage as s,network as n
class Basic(unittest.TestCase):
    def test_notification_fixed_arrivals(self):
        r=b.notification_metrics([1,5,10],20,10,1,2,3)
        self.assertAlmostEqual(r['poll_mean_delay_us'],14/3);self.assertEqual(r['polls'],2)
        self.assertAlmostEqual(r['irq_demand_fraction'],.3);self.assertAlmostEqual(r['poll_demand_fraction'],.1)
    def test_poll_demand_tradeoff(self):
        a=[1,5,10]
        self.assertGreater(b.notification_metrics(a,20,5)['poll_demand_fraction'],b.notification_metrics(a,20,10)['poll_demand_fraction'])
    def test_dma_units(self):
        r=b.transfer_cost(1000,1000,10,2,1)
        self.assertEqual(r['link_time_us'],1);self.assertEqual(r['pio_cpu_demand_us'],10);self.assertEqual(r['dma_cpu_demand_us'],3)
    def test_crc_single_flips(self):
        p=b'educational payload'
        for i in range(8*len(p)):self.assertNotEqual(b.crc32(p),b.crc32(b.flip_bits(p,[i])))
    def test_parity_double_flip(self):
        p=b'A';self.assertEqual(b.even_parity(p),b.even_parity(b.flip_bits(p,[0,1])))
    def test_hamming_all_single_errors(self):
        for x in range(16):
            enc=b.hamming_encode(x);self.assertEqual(b.hamming_decode(enc)[0],x)
            for i in range(7):
                bits=list(enc);bits[i]^=1
                self.assertEqual(b.hamming_decode(bits),(x,i+1,enc))
    def test_hamming_double_wrong(self):
        a=list(b.hamming_encode(0));a[0]^=1;a[1]^=1
        self.assertNotEqual(b.hamming_decode(a)[0],0)
class Storage(unittest.TestCase):
    def test_bandwidth_cap(self):
        r=s.device_model(4096,90,60,550,64);self.assertLessEqual(r['optimistic_MBps'],550+1e-9)
    def test_queue_depth_monotonic(self):
        a=s.device_model(4096,90,60,550,1);b=s.device_model(4096,90,60,550,8)
        self.assertGreater(b['optimistic_iops'],a['optimistic_iops'])
    def test_failure_tail(self):
        self.assertAlmostEqual(s.failure_tail(2,1,.1),.01)
        self.assertAlmostEqual(s.failure_tail(4,0,.1),1-.9**4)
    def test_raid(self):
        self.assertEqual(s.raid_scenario(6,4,.02)['data_drive_equivalents'],2)
        self.assertLess(s.raid_scenario(6,4,.02)['ideal_exceedance_probability'],s.raid_scenario(5,4,.02)['ideal_exceedance_probability'])
    def test_local_bounded_file(self):
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as d:
            rows=s.file_observations(d,repeats=1,size_MiB=1)
            self.assertEqual(len(rows),4);self.assertTrue(all(r['seconds']>0 for r in rows))
            self.assertEqual(list(Path(d).iterdir()),[])
class Network(unittest.TestCase):
    edges=[('A','B',1,1),('B','D',1,1),('A','C',2,10),('C','D',2,10)]
    def test_min_latency_route(self):self.assertEqual(n.route(self.edges,'A','D')['path'],('A','B','D'))
    def test_widest_route(self):self.assertEqual(n.route(self.edges,'A','D','widest')['path'],('A','C','D'))
    def test_disconnected(self):
        with self.assertRaises(ValueError):n.route([('A','B',1,1),('C','D',1,1)],'A','D')
    def test_bdp(self):
        r=n.window_bound(10,1,1250000)
        self.assertEqual(r['bdp_bytes'],1250000);self.assertEqual(r['ideal_Gbps'],10)
    def test_window_bound(self):self.assertAlmostEqual(n.window_bound(10,1,65536)['ideal_Gbps'],.524288)
    def test_queue_drops(self):
        r=n.fifo_queue([0]*10,1000,1,4);self.assertEqual(r['accepted'],4);self.assertEqual(r['dropped'],6)
    def test_queue_no_drops(self):
        r=n.fifo_queue(np.arange(10),1000,1,2);self.assertEqual(r['dropped'],0);self.assertEqual(r['mean_queue_wait_ms'],0)
    def test_loopback(self):
        rows=n.loopback_observation(100,4);self.assertEqual(len(rows),4);self.assertTrue(all(x['rtt_us']>0 for x in rows))
if __name__=='__main__':unittest.main()
