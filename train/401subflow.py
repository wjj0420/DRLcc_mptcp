from mininet.topo import Topo
from mininet.cli import CLI
from mininet.net import Mininet
from mininet.node import OVSBridge, Host, Controller
from mininet.link import TCIntf
from mininet.util import custom
import os
import shlex
import time
import random

linknum = 2
pprid = -1
testt = 10000

max_queue_size = [80, 120]
'''
packetsize=100000bit
max queue delay=queuesize*pakcetsize/bw
8000*10000/40 000000
'''


def get_iperf3_cmds(client, server, runtime, cc, time_interval):
    """
    Generate iperf3 commands to run on client/server pair.

    :param client:          mininet client reference
    :param server:          mininet server reference
    :param runtime:         time to run in seconds
    :param time_interval:   report interval for iperf3
    :param cc:              congestion control algorithm name to use
    :return:                tuple (cli_cmd, srv_cmd)
    """
    if cc == "drl":
        #file_name = 'ini/json50/0'+ cc + '_{}_iperf_rtt%d.json' % testt
        #file_name = 'json/test/0' + cc + '_{}_iperf_rtt%d.json' % testt
        file_name = '0' + cc + '_{}_iperf_rtt%d.json' % testt

    else:
        file_name = '0' + cc + '_{}_iperf_rtt%d.json'% testt
    client_cmd = ['iperf3', '-c', server.IP(), '-i', time_interval, '-t', runtime, '-4', '-C', cc, '-V', '-J', '-f',
                  'm']
    print("server.ip:%s", server.IP())
    client_cmd += ['&>', file_name.format(client)]

    # server_cmd = ['iperf3', '-s', '-4', '--one-off', '-f', 'm']
    server_cmd = ['iperf3', '-s', '-4', '-f', 'm']
    server_cmd += ['&>', file_name.format(server)]

    return map(str, client_cmd), map(str, server_cmd)


def run_iperf(net, cli, srv, cc, use_tcpdump, runtime, time_interval):
    cli_cmd, srv_cmd = get_iperf3_cmds(cli, srv, runtime, cc, time_interval)
    srv.sendCmd(srv_cmd)
    time.sleep(1)
    if use_tcpdump:
        pcap_file = cc +'_iperf2_dump%d.pcap'% testt
        dump_cmd = ['tcpdump', '-i', 'any', '-w', pcap_file, '&']
        dump_cmd = map(str, dump_cmd)
        cli.cmd(dump_cmd)
    cli.sendCmd(cli_cmd)

    start = time.time()
    t = time.time()
    link1 = net.links[0]

    for link in net.links:
        # print(link)
        if ('s1' in str(link)) & ('s3' in str(link)):
            link1 = link
        if ('s2' in str(link)) & ('s4' in str(link)):
            link2 = link

    # for link in net.links:
    #     # print(link)
    #     if ('s1' in str(link)) & ('s3' in str(link)):
    #         link1 = link
    #     if ('s2' in str(link)) & ('s4' in str(link)):
    #         link2 = link
    delay = ["90ms", "140ms", "90ms", "40ms"]
    i = 0
    #while (time.time() - start < runtime):

        #if time.time() - t >= 61:
            #net.configLinkStatus('s1', 's3', 'up')
            # link1.intf1.config(delay=delay[i], bw=50, max_queue_size=500, loss=0.01)
            # link2.intf1.config(delay=delay[i], bw=50, max_queue_size=500, loss=0.01)
            #t = time.time()
            # i = (i + 1) % 4

        #if time.time() - t >= 60:
            #net.configLinkStatus('s1', 's3', 'down')

    o = cli.waitOutput()
    cli.cmd('pkill -SIGINT tcpdump')
    srv.sendInt()
    _ = srv.monitor(timeoutms=100)
    time.sleep(1)


def setup_environment(CC):
    net = Mininet(topo=DoubleConnTopo(), switch=OVSBridge, intf=custom(TCIntf), controller=Controller)

    c0 = net.addController('c0')
    servermp = net.get("servermp")
    clientmp = net.get("clientmp")
    # client = net.get("client0","client1")
    # server = net.get("server0","server1")
    servermp.setIP("10.0.3.1", intf="servermp-eth0")

    for i in range(linknum):
        # client ip 10.0.2.*
        # server ip 10.0.3.*

        # client[i].setIP("10.0.2.%s"%(i+1),intf="client%s-eth0"%i)
        # client[i].cmd("ip rule add from 10.0.2.%s table %s"%(i+1,i+5))
        # client[i].cmd("ip route add 10.0.0.0/8 dev client%s-eth0 scope link table %s"%(i,i+5))
        # client[i].cmd("ip route add default via 10.0.3.%s dev client%s-eth0 table %s"%(i+2,i,i+5))
        #
        # server[i].setIP("10.0.3.%s"%(i+2),intf="server%s-eth0"%(i))

        # clientmp ip 10.0.1.*
        clientmp.setIP("10.0.1.%s" % (i + 1), intf="clientmp-eth%s" % i)
        clientmp.cmd("ip rule add from 10.0.1.%s table 1%s" % (i + 1, i + 1))
        clientmp.cmd("ip route add 10.0.0.0/8 dev clientmp-eth%s scope link table 1%s" % (i, i + 1))
        clientmp.cmd("ip route add default via 10.0.3.1 dev clientmp-eth%s table 1%s" % (i, i + 1))
    # set CC
    cc = CC
    clientmp.cmd('sudo sysctl -w net.ipv4.tcp_congestion_control=%s' % cc)
    return net


class DoubleConnTopo(Topo):

    def build(self):
        clientmp = self.addHost("clientmp")
        servermp = self.addHost("servermp")
        switch = []
        # client=[]
        # server=[]
        # s1----s(2*linknum+1)
        for i in range(3 * linknum):
            switch.append(self.addSwitch('s%s' % (i + 1)))
        switch.append(self.addSwitch('s%s' % (3 * linknum + 1)))

        # for i in range(linknum):
        #     client.append(self.addHost("client"+str(i)))
        #     server.append(self.addHost("server"+str(i)))

        # for i in range(linknum):
        #     self.addLink(switch[i], clientmp, bw=50, delay='10ms', max_queue_size=500, loss=0.01)
        #     self.addLink(switch[i], switch[i + linknum], bw=50, delay='10ms', max_queue_size=500, loss=0.01)
        #     self.addLink(switch[i + linknum], switch[i + 2 * linknum], bw=50, delay='10ms', max_queue_size=500,
        #                  loss=0.01)
        #     self.addLink(switch[i + 2 * linknum], switch[3 * linknum], bw=50, delay='10ms', max_queue_size=500,
        #                  loss=0.01)
        #     self.addLink(switch[3 * linknum], servermp, bw=100, delay='10ms', max_queue_size=500, loss=0.01)

        # 10,5,5,5 25 35
        # 10,7,8,10 35 45
        self.addLink(switch[0], clientmp, bw=50, delay='10ms', max_queue_size=100, loss=0)
        self.addLink(switch[0], switch[0 + linknum], bw=50, delay='5ms', max_queue_size=100, loss=0)
        self.addLink(switch[0 + linknum], switch[0 + 2 * linknum], bw=50, delay='5ms', max_queue_size=100, loss=0)
        self.addLink(switch[0 + 2 * linknum], switch[3 * linknum], bw=50, delay='5ms', max_queue_size=100, loss=0)

        self.addLink(switch[1], clientmp, bw=50, delay='10ms', max_queue_size=100, loss=0)
        self.addLink(switch[1], switch[1 + linknum], bw=50, delay='7ms', max_queue_size=100, loss=0)
        self.addLink(switch[1 + linknum], switch[1 + 2 * linknum], bw=50, delay='8ms', max_queue_size=100, loss=0)
        self.addLink(switch[1 + 2 * linknum], switch[3 * linknum], bw=50, delay='10ms', max_queue_size=100, loss=0)

        self.addLink(switch[3 * linknum], servermp, bw=100, delay='10ms', max_queue_size=100, loss=0)


if __name__ == '__main__':
    #cc1=["lia","olia","balia","wvegas","pcc","drl","cubic","reno"]
    #cc1 = ["drl","cubic","reno"]
    cc1 = ["drl"]
    #cc1=["olia"]
    count = 0
    count_cubic = cc1[0]

    # shrmem_pp = open('../../../id.txt', 'r')
    for c in range(len(cc1)):
        cc = cc1[c]
        NET = setup_environment(cc)
        NET.start()
        count_cubic = cc1[c]
        print(cc)
        os.system('sysctl -w net.mptcp.mptcp_path_manager=fullmesh')
        run_iperf(NET, NET.get("clientmp"), NET.get("servermp"), cc=cc, use_tcpdump=True, runtime=15,
                  time_interval=1)
        NET.stop()
        # os.system('mn -c')
