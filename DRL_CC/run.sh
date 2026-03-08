sudo sysctl -w net.mptcp.mptcp_enabled=1
sudo sysctl -w net.mptcp.mptcp_path_manager=ndiffports
sudo tc qdisc add dev ens32 root netem delay 100ms
sudo tc qdisc add dev ens36 root netem delay 100ms
#sudo tc qdisc add dev ens32 root tbf rate 1Mbit
#sudo tc qdisc add dev ens36 root tbf rate 1Mbit
make
sudo insmod drl.ko
sudo sysctl -w net.ipv4.tcp_congestion_control=drl

