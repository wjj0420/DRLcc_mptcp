import numpy as np
import matplotlib.pyplot as plt
cc = ["lia","olia","balia","wvegas","pcc","drl"]
rtt = [0,60,80]
for e in range(len(cc)):	
    for i in range(1,3):
	    data0 = np.load(cc[e]+'_rtt%d.npy'%i)
            data = [(d - rtt[i])/2 for d in data0]
	    mean = sum(data)/len(data)

	    plt.figure(figsize=(10,6))
	    plt.axhline(mean, color='red', linestyle='--', linewidth=1, label='Mean RTT: {:.2f} ms'.format(mean))
	    plt.plot(data, label='rtt%d'%i)
	    plt.xlabel('Step')
	    plt.ylabel('rtt(ms)')
	    plt.tight_layout()
	    plt.title('rtt Progression')
	    plt.legend()

	    plt.savefig(cc[e]+'_rtt%d_plot.png'%i)
	    #plt.show()

