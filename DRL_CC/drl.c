//
// Created by DELL on 2021/8/31.
//

#include <linux/module.h>
#include <net/tcp.h>
#include <linux/random.h>
#include <net/mptcp.h>
#include <linux/init.h>
#include <linux/types.h>
#include <net/sock.h>
#include <linux/netlink.h>
#include <linux/wait.h>
#include <linux/kthread.h>
#include <linux/spinlock.h>
#include <linux/sched.h>
#include <linux/err.h>

//#define USE_PERCENTAGES
#define DBG_PRINT(...) printk(__VA_ARGS__)

static struct task_struct *netlink_send_thread;
static struct task_struct *netlink_receive_thread;

#define NETLINK_KOBJECT_UEVENT     15
#define MSG_LEN          125
#define USER_PORT        100

struct state_msg{
    u32 throughput;
    u64 cwnd;
    u32 rtt;
    u32 mdev;
    u32 rate;
};
struct drl_data{
    u8 drl_pathid;
    u8 count;
    u32 drl_throughput;
    s64 drl_last_ack_time;
    s64 drl_ack_time;
    u32 drl_start_seq;
    u32 drl_end_seq;
    u64 drl_cwnd;
    u32 drl_rtt;
    u32 drl_mdev;
    u32 drl_rate;
};

struct sock *nlsk;
struct sk_buff *sk_receive;
struct sk_buff *nl_skb;

int send_msg(void *data);
int receive_msg(void *pdata);
int send_msg1(struct state_msg data[]);
int obtain_information(struct state_msg data[],struct sock *sk);
int send_count=10;

int send_flag = 0;
int receive_flag = 0;
int connection = 0;
int id = 0;
int receive_cwnd[2];
static struct state_msg *drl_state[2];

int obtain_information(struct state_msg data[],struct sock *sk){
    struct drl_data *drl = inet_csk_ca(sk);
    struct mptcp_tcp_sock *mptcp_sk;
    struct tcp_sock *tp = tcp_sk(sk);

    const struct mptcp_cb *mpcb = tp->mpcb;
    if (!mptcp(tcp_sk(sk)))
    {
        data[0].throughput = drl->drl_throughput;
        data[0].cwnd = drl->drl_cwnd;
        data[0].rtt = drl->drl_rtt;
        data[0].mdev = drl->drl_mdev;
        data[0].rate = drl->drl_rate;
        data[1].throughput = 0;
        data[1].cwnd = 0;
        data[1].rtt = 0;
        data[1].mdev = 0;
        data[1].rate = 0;
    }
    else{
        mptcp_for_each_sub(mpcb, mptcp_sk)
        {
            struct sock *curr_sk = mptcp_to_sock(mptcp_sk);
            struct drl_data *curr_drl = inet_csk_ca(curr_sk);

            //int pathid = curr_drl->drl_pathid;
            int pathid= tcp_sk(curr_sk)->mptcp->path_index-1;
            printk("int pathid:%d\n",pathid);
            data[pathid].throughput = curr_drl->drl_throughput;
            data[pathid].cwnd =  curr_drl->drl_cwnd;
            data[pathid].rtt = curr_drl->drl_rtt;
            data[pathid].mdev = curr_drl->drl_mdev;
            data[pathid].rate = curr_drl->drl_rate;

//            printk("pathid=%d, rtt=%d, mdev=%d, throughput=%d, cwnd=%d, rate=%d",
//                   curr_drl->drl_pathid,data[pathid].rtt,data[pathid].mdev,data[pathid].throughput,data[pathid].cwnd,data[pathid].rate);
        }
    }

    return 0;
}
static void drl_init(struct sock *sk){
    struct  drl_data *drl = inet_csk_ca(sk);
    int pathid = id%2;
    id++;
    printk("pathid:%d",pathid);

    drl->drl_pathid = pathid;
    drl->count = 0;
    drl->drl_start_seq = -1;
    drl->drl_end_seq = 0;
    drl->drl_ack_time = tcp_sk(sk)->tcp_mstamp;
    drl->drl_throughput = 0;
    drl->drl_last_ack_time = tcp_sk(sk)->tcp_mstamp;
    drl->drl_cwnd = 1;
    drl->drl_rtt = 0;
    drl->drl_mdev = 0;
    drl->drl_rate = 0;

    tcp_sk(sk)->snd_ssthresh = TCP_INFINITE_SSTHRESH;
    cmpxchg(&sk->sk_pacing_status, SK_PACING_NONE, SK_PACING_NEEDED);
}
static void drl_cong_avoid(struct sock *sk, u32 ack, u32 acked){
    struct drl_data* drl = inet_csk_ca(sk);
    //struct tcp_sock *tp = tcp_sk(sk);
    DBG_PRINT("in drl cong avoid\n");

}
static void set_cwnd(struct sock *sk, u32 cwnd){
    struct tcp_sock *tp = tcp_sk(sk);
    tp->snd_cwnd = cwnd;
}
static void drl_process(struct sock *sk, u32 ack, u32 acked) {

    struct drl_data *drl = inet_csk_ca(sk);
    struct tcp_sock *tsk = tcp_sk(sk);

    drl->drl_rtt = tcp_sk(sk)->srtt_us >> 3;
    drl->drl_mdev = tcp_sk(sk)->mdev_us >> 3;

    drl->drl_start_seq = drl->drl_end_seq;
    drl->drl_end_seq = tcp_sk(sk)->snd_nxt;
    if((drl->drl_end_seq - drl->drl_start_seq)==0){
        printk("^^^\n");
        return ;
    }
    drl->drl_last_ack_time = drl->drl_ack_time;
    drl->drl_ack_time = tcp_sk(sk)->tcp_mstamp;
    drl->drl_throughput = 9*drl->drl_throughput/10 + 150*(drl->drl_end_seq - drl->drl_start_seq) / (10*(drl->drl_ack_time - drl->drl_last_ack_time));
    printk("######drl_seq:%d,time:%d,throughput:%d\n",(drl->drl_end_seq - drl->drl_start_seq),drl->drl_ack_time - drl->drl_last_ack_time, drl->drl_throughput);
    drl->drl_cwnd = tcp_sk(sk)->snd_cwnd;
    printk("pathid:%d,snd_cwnd:%d",drl->drl_pathid,tcp_sk(sk)->snd_cwnd);
    drl->drl_rate = sk->sk_pacing_rate;
    drl->count++;


//********************
    struct state_msg data[2];
    obtain_information(data,sk);
//********************
    send_flag = 1;
    if (drl->count==10){
        if (mptcp(tcp_sk(sk))){
            send_msg1(data);
        }
        else{
            printk("tcp");
        }
        drl->count=0;
    }

//    while(receive_flag==0&&mptcp(tcp_sk(sk))){
//
//    }
    printk("receive_flag:%d",receive_flag);
    if (receive_flag > 0&&mptcp(tcp_sk(sk))) {
        receive_flag--;
        set_cwnd(sk, receive_cwnd[ tcp_sk(sk)->mptcp->path_index-1]);
       // set_cwnd(sk, (u32)50);
        printk("receive_cwnd=%d,cwnd=%d",receive_cwnd[drl->drl_pathid],tcp_sk(sk)->snd_cwnd);

    }
    else if(!mptcp(tcp_sk(sk))) {
        set_cwnd(sk, (u32)50);
    }
}
static u32 drl_ssthresh(struct sock *sk){
    return TCP_INFINITE_SSTHRESH; /* do not use ssthresh */
}
static u32 drl_undo_cwnd(struct sock *sk){
    DBG_PRINT("in undo cwnd\n");
    /*丢包后保持窗口不变*/
    return tcp_sk(sk)->snd_cwnd;
}

static struct tcp_congestion_ops tcp_drl_cong_ops __read_mostly = {
        .flags = TCP_CONG_NON_RESTRICTED,
        .name = "drl",
        .owner = THIS_MODULE,
        .init = drl_init,
        .undo_cwnd = drl_undo_cwnd,
        .ssthresh = drl_ssthresh,
        .cong_avoid = drl_process,
};
//接收函数
int receive_msg(void *pdata)
{
    struct sk_buff *skb = NULL;
    struct nlmsghdr *nlh_r = NULL;
    int *umsg;

    if(sk_receive->len >= nlmsg_total_size(0))
    {
        nlh_r = nlmsg_hdr(sk_receive);
        umsg = NLMSG_DATA(nlh_r);
//        printk("%d %d %d\n",*umsg,*(umsg+1),*(umsg+2));
        if(umsg[0]==2){
            receive_flag = 1;
            int i = 0;
            while(i<2){
                receive_cwnd[i] = *(umsg+i+1);
                printk("ok?????");
                i++;
            }
        }
        else if (umsg[0]==1){
            connection = 1;
            printk("receive ok");
        }
        else {
            connection = 0;
        }
    }
    return 0;
}
//发送函数

//send function 1
int send_msg1(struct state_msg data[]){
    struct nlmsghdr *nlh_s;
    char message[80];
    int ret;
    printk("rtt=%d, mdev=%d, throughput=%d, cwnd=%d, rate=%d",
          data[0].rtt,data[0].mdev,data[0].throughput,data[0].cwnd,data[0].rate);
    printk("rtt=%d, mdev=%d, throughput=%d, cwnd=%d, rate=%d",
           data[1].rtt,data[1].mdev,data[1].throughput,data[1].cwnd,data[1].rate);
    sprintf(message,"%d %d %d %d %d %d %d %d %d %d ",data[0].throughput,data[0].cwnd,data[0].rtt,data[0].mdev,data[0].rate,data[1].throughput,data[1].cwnd,data[1].rtt,data[1].mdev,data[1].rate);

/* 创建sk_buff 空间 */
    if(connection&&(send_flag==1)){
        int len = strlen(message);
        nl_skb = nlmsg_new(len, GFP_ATOMIC);
        if(!nl_skb){
            printk("netlink alloc failure\n");
        }
        /* 设置netlink消息头部 */
        nlh_s = nlmsg_put(nl_skb, 0, 0, NETLINK_USERSOCK, len, 0);
        if(nlh_s == NULL){
            printk("nlmsg_put failaure \n");
            return -1;
        }
        send_flag = 0;
        /* 拷贝数据发送 */
        memcpy(nlmsg_data(nlh_s), message, len);
        ret = netlink_unicast(nlsk, nl_skb, USER_PORT, 0);

    }
    return ret;
}
static void netlink_rcv_msg(struct sk_buff *skb)
{
    sk_receive = skb;
    receive_msg(NULL);
}

//回调函数
struct netlink_kernel_cfg cfg = {
        .input  = netlink_rcv_msg, /* set recv callback */
};


//模块初始化
static int __init drl_register(void)
{
    BUILD_BUG_ON(sizeof(struct drl_data) > ICSK_CA_PRIV_SIZE);
    DBG_PRINT(KERN_INFO "drl init reg\n");
    nlsk = (struct sock *)netlink_kernel_create(&init_net, NETLINK_USERSOCK, &cfg);
    return tcp_register_congestion_control(&tcp_drl_cong_ops);
}
static void __exit drl_unregister(void)
{
    if (nlsk){
        netlink_kernel_release(nlsk); /* release ..*/
        nlsk = NULL;
    }
    tcp_unregister_congestion_control(&tcp_drl_cong_ops);
}


module_init(drl_register);
module_exit(drl_unregister);

MODULE_LICENSE("Dual BSD/GPL");
MODULE_DESCRIPTION("TCP DRL (Performance-oriented Congestion Control)");
