#define main dnsp_proxy_main
#include "../dnsp-modern.c"
#undef main

static bool udp_dispatch_is_bounded(void) {
    int fd[2];
    if(socketpair(AF_UNIX,SOCK_DGRAM,0,fd)<0) return false;
    /* Three invalid messages fit in the queue. Two cross the byte budget. */
    static const unsigned char datagram[UDP_BATCH_BYTES/2+1]={[2]=0x80};
    int capacity=256*1024;
    bool ok=setsockopt(fd[0],SOL_SOCKET,SO_SNDBUF,&capacity,sizeof(capacity))==0 &&
            setsockopt(fd[1],SOL_SOCKET,SO_RCVBUF,&capacity,sizeof(capacity))==0 && nonblock(fd[1])==0;
    for(unsigned i=0;ok && i<3;i++)
        ok=send(fd[0],datagram,sizeof(datagram),MSG_DONTWAIT)==(ssize_t)sizeof(datagram);
    if(ok) {
        uint64_t before=metrics.invalid_queries;
        udp_io(fd[1]);
        ok=metrics.invalid_queries==before+2;
        udp_io(fd[1]);
        ok=ok && metrics.invalid_queries==before+3;
    }
    close(fd[0]);close(fd[1]);
    return ok;
}

static bool stale_retry_preserves_budget_and_replay_policy(void) {
    static const unsigned char request[]={
        0x12,0x34,1,0,0,1,0,0,0,0,0,0,0,0,1,0,1
    };
    if(!init_curl()) return false;
    multi=curl_multi_init();
    Query *q=calloc(1,sizeof(*q));
    bool ok=multi && q;
    if(ok) {
        q->request=malloc(sizeof(request));
        q->easy=curl_easy_init();
        ok=q->request && q->easy;
    }
    if(ok) {
        memcpy(q->request,request,sizeof(request));
        q->req_len=sizeof(request);
        ok=dns_parse(request,sizeof(request),NULL,&q->info)==DNS_OK &&
           curl_multi_add_handle(multi,q->easy)==CURLM_OK;
    }
    if(ok) {
        primary=(Upstream){.url="http://127.0.0.1:1/dns-query",.loopback_http=true};
        q->upstream=&primary;
        active=q;active_count=1;
        uint64_t deadline=clock_ms()+1000;
        q->attempt_deadline_ms=deadline;
        ok=!retry_stale_connection(q,CURLE_PEER_FAILED_VERIFICATION,0,0,0) &&
           !retry_stale_connection(q,CURLE_GOT_NOTHING,200,0,0) &&
           !retry_stale_connection(q,CURLE_GOT_NOTHING,0,403,0) &&
           !retry_stale_connection(q,CURLE_GOT_NOTHING,0,0,1);
        q->info.qtype=250;
        ok=ok && !retry_stale_connection(q,CURLE_GOT_NOTHING,0,0,0);
        q->info.qtype=1;
        q->resp_len=1;
        ok=ok && !retry_stale_connection(q,CURLE_GOT_NOTHING,0,0,0);
        q->resp_len=0;
        q->attempt_deadline_ms=clock_ms();
        ok=ok && !retry_stale_connection(q,CURLE_GOT_NOTHING,0,0,0);
        q->attempt_deadline_ms=deadline;
        ok=ok && retry_stale_connection(q,CURLE_HTTP2,0,0,0) &&
           q->retried_stale && q->attempt_deadline_ms<=deadline && active==q && active_count==1 &&
           !retry_stale_connection(q,CURLE_GOT_NOTHING,0,0,0);
    }
    if(q) remove_query(q);
    while(idle_easy_count) curl_easy_cleanup(idle_easies[--idle_easy_count]);
    if(multi) curl_multi_cleanup(multi);
    multi=NULL;primary=(Upstream){0};
    curl_global_cleanup();
    return ok;
}

static bool tcp_write_resumes_under_backpressure(void) {
    int fd[2];
    if(socketpair(AF_UNIX,SOCK_STREAM,0,fd)<0) return false;
    int send_buffer=4096;
    bool ok=setsockopt(fd[0],SOL_SOCKET,SO_SNDBUF,&send_buffer,sizeof(send_buffer))==0 &&
            nonblock(fd[0])==0 && nonblock(fd[1])==0;
    Client client={.fd=fd[0]};
    Query q={.client=&client};
    static unsigned char payload[TCP_MAX],wire[TCP_MAX+2];
    for(size_t i=0;i<sizeof(payload);i++) payload[i]=(unsigned char)(i^(i>>8));
    uint64_t satisfied=metrics.queries_satisfied, nxdomain=metrics.client_rcodes[3];
    if(ok) {
        reply_dns(&q,payload,sizeof(payload),0,true);
        uint64_t deadline=client.write_deadline;
        tcp_io(&client,POLLOUT);
        size_t first_write=client.sent;
        tcp_io(&client,POLLOUT); /* No room in the socket until the peer reads. */
        ok=first_write>0 && first_write<sizeof(wire) && client.sent==first_write &&
           deadline && tcp_deadline(&client,TCP_IDLE_MS)==deadline && metrics.queries_satisfied==satisfied && metrics.client_rcodes[3]==nxdomain;

        size_t received=0;
        while(ok && received<sizeof(wire)) {
            ssize_t n=recv(fd[1],wire+received,sizeof(wire)-received,0);
            if(n<=0) {ok=false;break;}
            received+=(size_t)n;
            tcp_io(&client,POLLOUT);
        }
        ok=ok && !client.out_head && !client.write_deadline && metrics.queries_satisfied==satisfied+1 &&
           be16(wire)==sizeof(payload) && !memcmp(wire+2,payload,sizeof(payload));
    }
    if(ok) {
        /* Completed replies queue behind each other and are written in order. */
        static const unsigned char first[16]={0xaa,0xbb,0x81,0x80},second[16]={0xcc,0xdd,0x81,0x80};
        reply_dns(&q,first,sizeof(first),0,true);
        reply_dns(&q,second,sizeof(second),0,true);
        ok=client.out_count==2 && client.out_head && client.out_head->next==client.out_tail &&
           client.write_deadline;
        tcp_io(&client,POLLOUT);
        unsigned char got[2*(sizeof(first)+2)];
        ok=ok && recv(fd[1],got,sizeof(got),MSG_WAITALL)==(ssize_t)sizeof(got) &&
           !client.out_head && !client.out_tail && !client.out_count && !client.write_deadline &&
           be16(got)==sizeof(first) && !memcmp(got+2,first,sizeof(first)) &&
           be16(got+2+sizeof(first))==sizeof(second) && !memcmp(got+4+sizeof(first),second,sizeof(second));
    }
    if(ok) {
        reply_dns(&q,payload,sizeof(payload),0,true);
        ok=client.out_head!=NULL;
        close(fd[1]);fd[1]=-1;
        tcp_io(&client,POLLOUT);
        ok=ok && client.fd<0 && !client.out_head && metrics.queries_satisfied==satisfied+3 && metrics.client_rcodes[3]==nxdomain+1;
    }
    close_client(&client);
    if(fd[1]>=0) close(fd[1]);
    return ok;
}

static bool peer_address(struct sockaddr_storage *peer,const char *text) {
    memset(peer,0,sizeof(*peer));
    struct sockaddr_in *v4=(struct sockaddr_in*)peer;
    struct sockaddr_in6 *v6=(struct sockaddr_in6*)peer;
    if(inet_pton(AF_INET,text,&v4->sin_addr)==1) {v4->sin_family=AF_INET;return true;}
    if(inet_pton(AF_INET6,text,&v6->sin6_addr)==1) {v6->sin6_family=AF_INET6;return true;}
    return false;
}
/* Replace the allow-list with SPECS and report whether each of ALLOWED/DENIED is classified correctly. */
static bool acl_decides(const char *const *specs,size_t spec_count,
                        const char *const *allowed,size_t allowed_count,
                        const char *const *denied,size_t denied_count) {
    allow_net_count=0;
    for(size_t i=0;i<spec_count;i++)
        if(!parse_client_net(specs[i],&allow_nets[allow_net_count++])) return false;
    struct sockaddr_storage peer;
    for(size_t i=0;i<allowed_count;i++)
        if(!peer_address(&peer,allowed[i]) || !client_allowed(&peer)) {
            fprintf(stderr,"expected %s to be allowed\n",allowed[i]);return false;
        }
    for(size_t i=0;i<denied_count;i++)
        if(!peer_address(&peer,denied[i]) || client_allowed(&peer)) {
            fprintf(stderr,"expected %s to be denied\n",denied[i]);return false;
        }
    return true;
}
#define ACL_CASE(specs,allowed,denied) \
    acl_decides(specs,sizeof(specs)/sizeof(*specs),allowed,sizeof(allowed)/sizeof(*allowed), \
                denied,sizeof(denied)/sizeof(*denied))
/* IPv6 is exercised here without needing an IPv6 loopback on the build host. */
static bool client_networks_match_both_address_families(void) {
    ClientNet net;
    static const char *const invalid[]={"","/8","1.2.3.4/","1.2.3.4/33","1.2.3.4/1x","1.2.3.4/0008","1.2.3",
                                        "::/129","::1::2","fe80::1%lo","localhost","10.0.0.256"};
    for(size_t i=0;i<sizeof(invalid)/sizeof(*invalid);i++)
        if(parse_client_net(invalid[i],&net)) {fprintf(stderr,"accepted %s\n",invalid[i]);return false;}
    if(!parse_client_net("10.1.2.3/25",&net) || net.family!=AF_INET || net.prefix!=25 ||
       memcmp(net.addr,"\x0a\x01\x02\x00",4)) return false; /* host bits are cleared */
    if(!parse_client_net("fe80::1:2/10",&net) || net.family!=AF_INET6 || net.prefix!=10 ||
       net.addr[0]!=0xfe || net.addr[1]!=0x80 || net.addr[2] || net.addr[15]) return false;
    if(!parse_client_net("192.0.2.9",&net) || net.prefix!=32 ||
       !parse_client_net("2001:db8::",&net) || net.prefix!=128) return false;

    bool ok;
    {   /* Both families in one list; an IPv4-mapped IPv6 peer is judged as IPv4. */
        static const char *const specs[]={"2001:db8::/32","192.0.2.0/24"};
        static const char *const allowed[]={"2001:db8::1","2001:db8:ffff::1","192.0.2.77","::ffff:192.0.2.77"};
        static const char *const denied[]={"2001:db9::1","192.0.3.1","::ffff:192.0.3.1","::1","10.0.0.1"};
        ok=ACL_CASE(specs,allowed,denied);
    }
    {   /* ::/0 admits every native IPv6 address and no IPv4 one, mapped or not. */
        static const char *const specs[]={"::/0"};
        static const char *const allowed[]={"::1","fe80::1","2001:db8::5"};
        static const char *const denied[]={"10.0.0.1","::ffff:10.0.0.1"};
        ok=ok && ACL_CASE(specs,allowed,denied);
    }
    {   /* A prefix that ends inside a byte. */
        static const char *const specs[]={"fe80::/10","10.1.2.3/25"};
        static const char *const allowed[]={"fe80::1","febf:ffff::1","10.1.2.0","10.1.2.127"};
        static const char *const denied[]={"fec0::1","fe7f::1","10.1.2.128","10.1.3.1","10.1.1.255"};
        ok=ok && ACL_CASE(specs,allowed,denied);
    }
    {   /* A /64 on a byte boundary, and a single host. */
        static const char *const specs[]={"2001:db8:0:1::/64","192.0.2.9"};
        static const char *const allowed[]={"2001:db8:0:1::7","2001:db8:0:1:ffff:ffff:ffff:ffff","192.0.2.9"};
        static const char *const denied[]={"2001:db8:0:2::7","2001:db8::1","192.0.2.8","192.0.2.10"};
        ok=ok && ACL_CASE(specs,allowed,denied);
    }
    struct sockaddr_storage peer;
    if(!peer_address(&peer,"203.0.113.5")) return false;
    allow_net_count=0;
    ok=ok && client_allowed(&peer); /* no list: everybody */
    struct sockaddr_storage unix_peer={0};
    unix_peer.ss_family=AF_UNIX;
    ok=ok && client_allowed(&unix_peer);
    allow_net_count=1; /* a list is active: families it cannot describe are refused */
    ok=ok && !client_allowed(&unix_peer);
    allow_net_count=0;
    return ok;
}
static bool source_inflight_groups_by_address(void) {
    Query a={0},b={0},c={0},d={0},e={0};
    struct sockaddr_storage probe;
    if(!peer_address(&a.source,"192.0.2.1") || !peer_address(&b.source,"192.0.2.1") ||
       !peer_address(&c.source,"2001:db8:0:1::5") || !peer_address(&d.source,"2001:db8:0:1::9") ||
       !peer_address(&e.source,"2001:db8:0:2::5")) return false;
    a.next=&b;b.next=&c;c.next=&d;d.next=&e;
    Query *saved=active;
    active=&a;
    bool ok=peer_address(&probe,"192.0.2.1") && source_inflight(&probe)==2;
    ok=ok && peer_address(&probe,"192.0.2.2") && source_inflight(&probe)==0;
    ok=ok && peer_address(&probe,"2001:db8:0:1::ffff") && source_inflight(&probe)==2; /* same /64 */
    ok=ok && peer_address(&probe,"2001:db8:0:2::1") && source_inflight(&probe)==1;
    ok=ok && peer_address(&probe,"::ffff:192.0.2.1") && source_inflight(&probe)==0; /* families stay apart */
    active=saved;
    return ok;
}

int main(void) {
    Query q={0};
    char body[]="dns";
    if(collect(body,1,0,&q)!=0 || q.response || q.resp_len) return 1;
    if(collect(body,1,3,&q)!=3 || q.resp_len!=3 || memcmp(q.response,body,3)) {
        free(q.response);
        return 2;
    }
    free(q.response);

    const curl_socket_t fd=5;
    if(on_curl_socket(NULL,fd,CURL_POLL_IN,NULL,NULL)) return 3;
    uint64_t old=curl_sockets[0].generation;
    if(!curl_socket_still_watched(fd,old)) return 4;
    if(on_curl_socket(NULL,fd,CURL_POLL_REMOVE,NULL,NULL) ||
       on_curl_socket(NULL,fd,CURL_POLL_IN,NULL,NULL)) return 5;
    if(curl_socket_still_watched(fd,old)) return 6;

    uint64_t current=curl_sockets[0].generation;
    if(!curl_socket_still_watched(fd,current) ||
       on_curl_socket(NULL,fd,CURL_POLL_OUT,NULL,NULL)) return 7;
    if(curl_socket_still_watched(fd,current)) return 8;

    if(select_http_version(0,0,false)!=CURL_HTTP_VERSION_1_1 ||
       select_http_version(CURL_VERSION_HTTP2,0,false)!=CURL_HTTP_VERSION_2TLS ||
       select_http_version(CURL_VERSION_HTTP2,0x075800,true)!=CURL_HTTP_VERSION_NONE) return 9;
#if LIBCURL_VERSION_NUM >= 0x074200
    const int h2h3=CURL_VERSION_HTTP2|CURL_VERSION_HTTP3;
    if(select_http_version(h2h3,0x075800,false)!=CURL_HTTP_VERSION_2TLS ||
       select_http_version(h2h3,0x075800,true)!=CURL_HTTP_VERSION_3 ||
       select_http_version(h2h3,0x075700,true)!=CURL_HTTP_VERSION_NONE) return 9;
#endif

    static Client client={.fd=1};
    /* submit() may rewrite a query in place (it removes client EDNS options). */
    unsigned char request[]={
        0x12,0x34,1,0,0,1,0,0,0,0,0,0,0,0,1,0,1
    };
    active_count=MAX_ACTIVE;
    if(!submit(request,sizeof(request),&client,-1,NULL,0,(UdpLocal){0}) || client.inflight ||
       active_count!=MAX_ACTIVE || metrics.overload!=1) return 10;
    const OutFrame *reply=client.out_head;
    bool valid=reply && !reply->next && reply->len==sizeof(request)+2 && be16(reply->data)==sizeof(request) &&
               be16(reply->data+2)==0x1234 && (reply->data[5]&15)==2;
    free(client.out_head);client.out_head=client.out_tail=NULL;client.out_count=0;
    if(!valid) return 11;
    if(!udp_dispatch_is_bounded()) return 12;
    if(!tcp_write_resumes_under_backpressure()) return 13;
    if(!stale_retry_preserves_budget_and_replay_policy()) return 14;
    if(!client_networks_match_both_address_families()) return 15;
    return source_inflight_groups_by_address()?0:16;
}
