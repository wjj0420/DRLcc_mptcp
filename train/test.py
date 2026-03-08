import os
from mininet.net import Mininet
from mininet.node import Controller,RemoteController
from mininet.cli import CLI
from mininet.link import Intf
from mininet.log import setLogLevel, info

def ToRealnet():
    net = Mininet(topo=None, build=False)
    info('*** Adding controller\n')
    net.addController(name='cotyb')

    info('*** Adding switches\n')
    s1 = net.addSwitch('s1')

    info('*** Adding hosts\n')
    h1 = net.addHost('h1', ip='10.103.238.220')
    h2 = net.addHost('h2', ip='127.0.0.1')

    info('*** Adding links\n')
    net.addLink(h1,s1)
    net.addLink(h2,s1)

    info('*** Starring network\n')
    net.start()
    #os.popen('ovs-vsctl add-port s1 ens32')
    # h1.cmd('dhclient '+h1.defaultIntf().name)
    # h2.cmd('dhclient '+h2.defaultIntf().name)
    CLI(net)
    net.stop()

if __name__ == '__main__':
    setLogLevel('info')
    ToRealnet()