#include <stdio.h>
#include <stdlib.h>
#include <sys/socket.h>
#include <string.h>
#include <linux/netlink.h>
#include <sys/shm.h>
#include <stdint.h>
#include <unistd.h>
#include <errno.h>
#include <time.h>

#define NETLINK_KOBJECT_UEVENT    15
#define MSG_LEN         125
#define MAX_PLOAD       125

#define u8 unsigned char
#define u32 unsigned int
#define u64 unsigned long long
#define s64 signed long long

#define Shm_addrees 1203 //共享内存地址标识

static key_t key_write=12345;
static int shmem_size_write = 200; //共享内存
static char *shared_memory_write;
static int shmid_write;//共享内存地址标识

static key_t key_read=123456;
static int shmem_size_read = 200;
static char *shared_memory_read;
static int shmid_read;

static int count_write = 1;
static int count_read = 0;
struct state_msg{
    u8 pathid;
    u32 throughput;
    u64 cwnd;
    u32 rtt;
    u32 mdev;
    u32 rate;
};
typedef struct _user_msg_info
{
    struct nlmsghdr hdr;
    ulong  msg[MSG_LEN];
} user_msg_info;
//

int share_memory_init(){
    if ((shmid_write = shmget(key_write, shmem_size_write, IPC_CREAT | 0666)) < 0)
    {
        printf("Error getting shared memory id1\n");
        return 0;
    }
    if ((shared_memory_write = (char*)shmat(shmid_write, NULL, 0)) == (char *) -1)
    {
        printf("Error attaching shared memory id");
        return 0;
    }

    if ((shmid_read = shmget(key_read, shmem_size_read, IPC_CREAT | 0666)) < 0)
    {
        printf("Error getting shared memory id2\n");
        return 0;
    }
    if ((shared_memory_read = (char*)shmat(shmid_read, NULL, 0)) == (char *) -1)
    {
        printf("Error attaching shared memory id");
        return 0;
    }
    sprintf(shared_memory_write,"%d ",-1);
    printf("share memory init\n");
}

int share_memory_write_data(char *data,int cwnd[]){
    memset(shared_memory_write,0,shmem_size_write);
   //memset(shared_memory_read,0,shmem_size_read);
    char message[80],medium[80],*token;

    sprintf(message,"%d ",count_write);
    strcat(message,data);
    count_write = (count_write+1)%100;
    memcpy(shared_memory_write,message,strlen(message));

    for (int i=0; i<10;i++){
        token = strtok_r(data, " ", &data);
        if (i==1||i==6){
            cwnd[i/5] = atoi(token);
        }
    }
    return 0;
}
FILE *fpa=NULL;
int share_memory_read_data(int cwnd[]){
    //fpa= fopen("ok.txt","a+");

    char *token;
    //char *saveptr = shared_memory_read;
    char *saveptr;
   // printf("**********saveptr:%s\n",shared_memory_read);
    clock_t start,finish;
    start=clock();
    while(1){
        //saveptr = shared_memory_read;
       // printf("#############################shared_memory_readtr:%s\n",shared_memory_read);
        token = strtok_r(shared_memory_read, " ", &saveptr);
        if(strlen(saveptr)==0){
            //printf("@@@@@@@@@@@\n");
            sleep(0.5);
        }
        if (atoi(token)==(count_read+1)%100){
            count_read = atoi(token);
            break;
        }
       // fprintf(fpa,"token:\n");
        //break;

    }
    finish=clock();
    double duration;
    duration=(double)(finish-start)/CLOCKS_PER_SEC;
   // printf("@@@@@@@@@@time:%f\n",duration);
    if(strlen(saveptr)==0){
        printf("NULL\n");
        return 0;
    }
    printf("cwnd[0]:%d,cwnd[1]:%d\n",cwnd[0],cwnd[1]);
    token = strtok_r(saveptr, " ", &saveptr);
    cwnd[0] = atoi(token)*cwnd[0]/100;
    printf("cwnd[0]:%d,%d,%s\n",cwnd[0],atoi(token),saveptr);

//    token = strtok_r(saveptr, " ", &saveptr);
    cwnd[1] = atoi(saveptr)*cwnd[1]/100;
    printf("cwnd[1]:%d,%d\n",cwnd[1],atoi(saveptr));
    if (cwnd[0]<=0){
        cwnd[0] = 10;
    }
    if (cwnd[1]<=0){
        cwnd[1] = 10;
    }

    return 0;
}
void share_memory_exit(){
    shmdt(shared_memory_write); //断开映射
    shmctl(shmid_write, IPC_RMID, NULL);//释放共享内存地址
    shmdt(shared_memory_read);
    shmctl(shmid_read, IPC_RMID, NULL);
    printf("close\n");
}

int connect_init(){
    int skfd;
    socklen_t len;
    struct sockaddr_nl saddr;

    /* 创建NETLINK socket */
    skfd = socket(AF_NETLINK, SOCK_RAW, NETLINK_USERSOCK);
    if(skfd == -1)
    {
        perror("create socket error\n");
        return -1;
    }
    /*send*/
    memset(&saddr, 0, sizeof(saddr));
    saddr.nl_family = AF_NETLINK; //AF_NETLINK
    saddr.nl_pid = 100;  //端口号(port ID)
    saddr.nl_groups = 0;
    if(bind(skfd, (struct sockaddr *)&saddr, sizeof(saddr)) != 0)
    {
        perror("bind() error\n");
        close(skfd);
        return -1;
    }
    printf("netlink connect init\n");
    return skfd;
}

void* send_msg(int input[],int skfd,int n){

    int data[3];
    if (n==3){
        data[0] = 1;
    }
    else {
        data[0] = 2;
    }
    data[1]=input[0];
    data[2]=input[1];

    int ret;
    int nlen;

    nlen=sizeof(int)*3;

    struct sockaddr_nl daddr;
    struct nlmsghdr *nlh = NULL;

    /*receive*/
    memset(&daddr, 0, sizeof(daddr));
    daddr.nl_family = AF_NETLINK;
    daddr.nl_pid = 0; // to kernel
    daddr.nl_groups = 0;
    /*content*/
    nlh = (struct nlmsghdr *)malloc(NLMSG_SPACE(MAX_PLOAD));
    memset(nlh, 0, sizeof(struct nlmsghdr));
    nlh->nlmsg_len = NLMSG_SPACE(MAX_PLOAD);
    nlh->nlmsg_flags = 0;
    nlh->nlmsg_type = 0;
    nlh->nlmsg_seq = 0;
    nlh->nlmsg_pid = 100; //self port

    memcpy(NLMSG_DATA(nlh), data, nlen);
    ret = sendto(skfd, nlh, nlh->nlmsg_len, 0, (struct sockaddr *)&daddr, sizeof(struct sockaddr_nl));

    if(!ret)
    {
        perror("sendto error\n");
        close(skfd);
        exit(-1);
    }
    printf("send kernel:%d %d %d\n",data[0],data[1],data[2]);
//    free((void *)nlh);
}
int count1=0;
void recv_msg(int skfd){
    int ret;
    int len;
    struct state_msg* data;
    user_msg_info u_info;
    struct sockaddr_nl daddr;
    /*receive，内核信息设置*/
    memset(&daddr, 0, sizeof(daddr));
    daddr.nl_family = AF_NETLINK;
    daddr.nl_pid = 0; // to kernel
    daddr.nl_groups = 0;

    memset(&u_info, 0, sizeof(u_info));
    len = sizeof(struct sockaddr_nl);
    ret = recvfrom(skfd, &u_info, sizeof(user_msg_info), 0, (struct sockaddr *)&daddr, &len);
    printf("ok\n");

    FILE *fpr=NULL;
    FILE *fpw=NULL;
    fpr= fopen("logr.txt","a+");
    fpw= fopen("logw.txt","a+");

    if(ret)
    {
        int cwnd[2] = {2,2};
        data = u_info.msg;

        printf("first step:share_memory_write_data c--->python\n");
        share_memory_write_data(data,cwnd);
        fprintf(fpr,"%s\n",data);

        printf("second step:share_memory_read_data c<---python\n");
        share_memory_read_data(cwnd);
        fprintf(fpw,"%d,cwnd:%d,%d\n",count1,cwnd[0],cwnd[1]);

        printf("third step:send_msg c--->kernel\n");
        send_msg(cwnd,skfd,2);

        count1++;

    }
    fclose(fpr);
    fclose(fpw);


}

void free_connection(int skfd){
    close(skfd);
}



int main() {
    share_memory_exit();
    int sd;

    //初始化连接，发送数据不需要bind,只有收数据才需要
    sd = connect_init();
    share_memory_init();
    int send[2] = {0,0};
    //向内核发送数据
    send_msg(send,sd,3);
    //从内核接收数据
    long int num=0;
    while(1){
        recv_msg(sd);
        //num++;
        //printf("num: %d\n",num);
    }




    free_connection(sd);
    share_memory_exit();
    return 0;
}
