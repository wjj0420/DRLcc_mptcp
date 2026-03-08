# coding=utf-8
import pyshark
import re
import numpy as np

def calculate_rtt(pcap_file):
    capture = pyshark.FileCapture(pcap_file, display_filter="tcp.analysis.ack_rtt")
    # rtt_list = []
    rtt1_list = []
    rtt2_list = []
    # rtt3_list = []
    # rtt4_list = []
    keys = []
    for packet in capture:
        try:
            src_ip = packet.ip.src
            dst_ip = packet.ip.dst
            src_port = packet.tcp.srcport
            dst_port = packet.tcp.dstport

            lines = str(packet.tcp).strip().splitlines()
            # print(lines)
            field = "The RTT to ACK the segment was:"
            data = [line.strip() for line in lines if field in line]
            # data = lines[60].strip()
            # print(data)
            rtt_match = re.search(r'\d+\.\d+', data[0])
            rtt_s = float(rtt_match.group())
            rtt_ms = rtt_s*1000
            # print(f"RTT: {rtt_ms: .6f} ms")
            # rtt_list.append(rtt_ms)
            key0 = f"{src_ip}-{dst_ip}"
            # flag = 0
            # for key in keys:
            #     if key0 == key:
            #         flag = 1
            # if flag == 0:
            #     keys.append(key0)
            #     print(key0)
            if key0 == f"10.0.3.1-10.0.1.1":
                rtt1_list.append(rtt_ms)
            elif key0 == f"10.0.3.1-10.0.1.2":
                rtt2_list.append(rtt_ms)
            # elif key0 == f"10.0.1.1-10.0.3.1":
            #     rtt3_list.append(rtt_ms)
            # elif key0 == f"10.0.1.2-10.0.3.1":
            #     rtt4_list.append(rtt_ms)
            # print(f"RTT for {key}: {rtt_ms: .6f} ms")
        except AttributeError:
            pass

    capture.close()

    return rtt1_list, rtt2_list

if __name__ == "__main__":
    cc = ["pcc"]
    for i in range(len(cc)):
        pcap_file_path = cc[i] + "_iperf2_dump.pcap"
        rtt1_list, rtt2_list = calculate_rtt(pcap_file_path)
        # print(len(rtt_list))
        print(len(rtt1_list))
        print(len(rtt2_list))
        # print(len(rtt3_list))
        # print(len(rtt4_list))
        # rtt_np = np.array(rtt_list)
        # np.save('rtt0.npy', rtt_np)
        rtt1_np = np.array(rtt1_list)
        np.save(cc[i]+'_rtt1.npy', rtt1_np)
        rtt2_np = np.array(rtt2_list)
        np.save(cc[i]+'_rtt2.npy', rtt2_np)
        print(cc[i])
        # rtt3_np = np.array(rtt3_list)
        # np.save('rtt3.npy', rtt3_np)
        # rtt4_np = np.array(rtt4_list)
        # np.save('rtt4.npy', rtt4_np)
        # calculate_rtt(pcap_file_path)
    print("OVER!!")
