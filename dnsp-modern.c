#define _GNU_SOURCE
#define _DEFAULT_SOURCE
#define _POSIX_C_SOURCE 200809L
#include "dnsp-platform.h"
#include <errno.h>
#include <inttypes.h>
#include <signal.h>
#include <stdatomic.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "dnsp-service.h"
#include "dnsp-policy.h"

#ifndef DNSP_VERSION
#define DNSP_VERSION "dev"
#endif

/* DNS/DoH forwarder. All descriptors and CURL handles are
 * owned by one event loop. Do not call libcurl from another thread. */
enum { DNS_HEADER=12, UDP_RX_MAX=65527, UDP_REPLY_MAX=4096, UDP_REPLY_DEFAULT=1232, TCP_MAX=65535,
       MAX_ACTIVE=128, MAX_CLIENTS=128, MAX_UDP_WAITERS=8, MAX_LISTENERS=8,
       TCP_MAX_PER_SOURCE=32, TCP_PRESSURE_CLIENTS=MAX_CLIENTS*3/4, TCP_PRESSURE_IDLE_MS=3000,
       UDP_BATCH_PACKETS=32, UDP_BATCH_BYTES=64*1024, DNS_MAX_POINTER_HOPS=128,
       MAX_METRICS_CLIENTS=16, MAX_CURL_SOCKETS=1024, TCP_IDLE_MS=15000,
       TCP_IO_MS=15000, METRICS_IDLE_MS=3000, DOH_CONNECT_MS=1500, DOH_TIMEOUT_MS=3000,
       MIN_TIMEOUT_MS=100, MAX_DOH_TIMEOUT_MS=60000, MAX_TCP_TIMEOUT_MS=600000,
       DNS_OPT_SIZE=11, CACHE_MAX_ENTRIES=1024, CACHE_MAX_QUERY=DNS_HEADER+255+4+DNS_OPT_SIZE,
       CACHE_MAX_REPLY=4096, CACHE_MAX_ANSWERS=128, CACHE_MAX_TTL=3600,
       CACHE_WAYS=2, CACHE_MAX_KEY=3+255,
       CACHE_STALE_TTL=30, CACHE_STALE_MAX_SECONDS=259200 }; /* RFC 8767 suggests 30 s and 1-3 days */
enum { MAX_IDLE_EASIES=16, MAX_PARALLEL_BACKUPS=16 };
/* Queries a TCP connection may have outstanding (dispatched upstream or with
 * the reply not yet written). Beyond that, frames wait in the kernel buffer. */
enum { TCP_MAX_PIPELINE=4 };
/* Pipelined queries beyond a connection's first only use shared-pool headroom,
 * so a few pipelining clients cannot starve UDP and other TCP clients. */
enum { TCP_PARALLEL_ACTIVE_LIMIT=MAX_ACTIVE*3/4 };
static unsigned udp_reply_max=UDP_REPLY_DEFAULT;
static atomic_bool stopping;
/* A process signal can be delivered to a libcurl resolver thread. */
_Static_assert(ATOMIC_BOOL_LOCK_FREE==2,"SIGUSR1 requires a lock-free atomic flag");
static atomic_bool report_requested;
static atomic_bool reload_requested;
static void request_reload(int sig) {
    (void)sig;
    atomic_store_explicit(&reload_requested,true,memory_order_relaxed);
}
static void stop_now(int sig) { (void)sig; stopping=1; }
static void request_report(int sig) {
    (void)sig;
    atomic_store_explicit(&report_requested,true,memory_order_relaxed);
}
static uint16_t be16(const unsigned char *p) { return (uint16_t)(((unsigned)p[0]<<8)|p[1]); }
static uint32_t be32(const unsigned char *p) { return ((uint32_t)be16(p)<<16)|be16(p+2); }
static uint64_t clock_ms(void) { return dnsp_clock_ms(false); }

typedef struct {
    size_t remaining_pointers;
    unsigned char *ttl_bytes; /* One bit per byte the proxy may rewrite. */
} DnsNames;

static bool touches_ttl(const unsigned char *map,size_t at,size_t len) {
    for(size_t i=at;i<at+len;i++)
        if(map[i/8]&(1u<<(i%8))) return true;
    return false;
}

/* Expand DNS names, rejecting out-of-bounds and forward compression pointers.
 * The expanded wire representation is case-folded for QNAME comparison only. */
static bool dns_name(const unsigned char *p,size_t n,size_t *offset,
                     unsigned char out[256],size_t *outlen,bool compression,DnsNames *names) {
    size_t at=*offset, end=0, used=0;
    unsigned hops=0;
    bool jumped=false;
    for(;;) {
        if(at>=n) return false;
        unsigned len=p[at];
        if((len&0xc0)==0xc0) {
            if(!compression || at+1>=n || hops==DNS_MAX_POINTER_HOPS || !names->remaining_pointers ||
               (jumped && names->ttl_bytes && touches_ttl(names->ttl_bytes,at,2))) return false;
            size_t target=((size_t)(len&0x3f)<<8)|p[at+1];
            if(target<DNS_HEADER || target>=at) return false; /* header or forward reference */
            hops++;
            names->remaining_pointers--;
            if(!jumped) end=at+2;
            n=at; /* The encoded occurrence must end before this pointer. */
            at=target; jumped=true;
            continue;
        }
        if(len&0xc0 || len>63 || at+1+len>n || used+1+len>255 ||
           (jumped && names->ttl_bytes && touches_ttl(names->ttl_bytes,at,1+len))) return false;
        out[used++]=(unsigned char)len;
        for(unsigned k=0;k<len;k++) {
            unsigned char c=p[at+1+k];
            out[used++]=(c>='A' && c<='Z')?(unsigned char)(c+('a'-'A')):c;
        }
        at+=1+len;
        if(!len) { *offset=jumped?end:at; *outlen=used; return true; }
    }
}
/* Validate RDATA name fields that can carry compression, including the
 * legacy types listed in RFC 3597 section 4. Unknown types stay opaque. */
static bool dns_rr_names(const unsigned char *p,size_t pos,size_t end,uint16_t type,DnsNames *state) {
    bool compression=true,opaque_suffix=false;
    size_t prefix=0,tail=0;
    unsigned names=1;
    switch(type) {
        case 2: case 3: case 4: case 5: case 7: case 8: case 9: case 12:
            break; /* NS, MD, MF, CNAME, MB, MG, MR, PTR */
        case 6: names=2;tail=20;break; /* SOA */
        case 14: case 17: names=2;break; /* MINFO, RP */
        case 15: case 18: case 21: prefix=2;break; /* MX, AFSDB, RT */
        case 24: prefix=18;opaque_suffix=true;break; /* SIG */
        case 26: prefix=2;names=2;break; /* PX */
        case 30: opaque_suffix=true;break; /* NXT */
        case 33: prefix=6;break; /* SRV, accept older senders using compression */
        case 35: /* NAPTR order and preference, then three character strings. */
            if(end-pos<4) return false;
            pos+=4;
            for(unsigned i=0;i<3;i++) {
                if(pos==end) return false;
                size_t len=p[pos++];
                if(len>end-pos) return false;
                pos+=len;
            }
            break;
        case 39: compression=false;break; /* DNAME */
        default: return true;
    }
    if(end-pos<prefix+tail) return false;
    pos+=prefix;
    end-=tail;
    unsigned char name[256];size_t name_len;
    for(unsigned i=0;i<names;i++)
        if(!dns_name(p,end,&pos,name,&name_len,compression,state)) return false;
    return opaque_suffix || pos==end;
}
static bool dns_opt_options(const unsigned char *p,size_t pos,size_t end) {
    while(pos<end) {
        if(end-pos<4) return false;
        size_t len=be16(p+pos+2);
        pos+=4;
        if(len>end-pos) return false;
        pos+=len;
    }
    return true;
}
typedef struct {
    size_t question_end;
    size_t final_opt_rdlen;
    uint16_t udp_limit;
    uint16_t qtype,qclass;
    unsigned char qname[256]; size_t qname_len;
    unsigned char opcode,opt_ext_rcode,opt_version;
    bool has_opt,opt_do,message_signature;
} DnsInfo;
typedef enum { DNS_OK, DNS_DROP, DNS_FORMERR, DNS_NOTIMP } DnsResult;

/* Parse the DNS envelope without imposing a QTYPE or QCLASS allowlist.
 * Preserve a complete question for local errors, or use a header-only reply. */
static DnsResult dns_parse(const unsigned char *p,size_t n,const DnsInfo *request,DnsInfo *info) {
    bool response=request!=NULL;
    if(n<DNS_HEADER || n>TCP_MAX || !!(p[2]&0x80)!=response) return DNS_DROP;
    *info=(DnsInfo){.question_end=DNS_HEADER,.udp_limit=512,.opcode=(unsigned char)(p[2]&0x78)};
    if(response && info->opcode!=request->opcode) return DNS_FORMERR;
    if(!response && info->opcode!=0) return DNS_NOTIMP; /* single-exchange QUERY service */

    uint16_t questions=be16(p+4);
    if(questions>1 || (p[3]&0x40) || (!response && (p[3]&0x0f))) return DNS_FORMERR;
    size_t pos=DNS_HEADER;
    unsigned char ttl_bytes[(TCP_MAX+7)/8];
    /* Backward references can only reach TTLs recorded before the name. */
    DnsNames names={.remaining_pointers=n,.ttl_bytes=response?ttl_bytes:NULL};
    if(response) memset(ttl_bytes,0,(n+7)/8);
    unsigned char name[256];size_t name_len=0;
    if(questions) {
        if(!dns_name(p,n,&pos,info->qname,&info->qname_len,response,&names) ||
           pos+4>n) return DNS_FORMERR;
        info->qtype=be16(p+pos);info->qclass=be16(p+pos+2);
        pos+=4;
        info->question_end=pos;
        if(response && (info->qname_len!=request->qname_len ||
           memcmp(info->qname,request->qname,info->qname_len)!=0 ||
           info->qtype!=request->qtype || info->qclass!=request->qclass)) return DNS_FORMERR;
    }

    size_t counts[3]={be16(p+6),be16(p+8),be16(p+10)};
    bool transfer=!response && (info->qtype==251 || info->qtype==252); /* IXFR, AXFR */
    if(!response && !transfer && (counts[0] || counts[1])) return DNS_FORMERR;
    for(size_t section=0;section<3;section++) {
        for(size_t i=0;i<counts[section];i++) {
            size_t owner=pos;
            if(!dns_name(p,n,&pos,name,&name_len,true,&names) || pos+10>n) return DNS_FORMERR;
            uint16_t type=be16(p+pos),klass=be16(p+pos+2),rdlen=be16(p+pos+8);
            if(section==2 && (type==24 || type==250)) info->message_signature=true;
            unsigned char ext_rcode=p[pos+4];
            bool opt_do=(p[pos+6]&0x80)!=0;
            if(response && type!=41) {
                for(size_t ttl=pos+4;ttl<pos+8;ttl++)
                    ttl_bytes[ttl/8]|=(unsigned char)(1u<<(ttl%8));
            }
            pos+=10;
            if(type==41) {
                if(section!=2 || info->has_opt) return DNS_FORMERR;
                info->has_opt=true; /* retain a minimal OPT even for malformed option data */
                info->opt_ext_rcode=ext_rcode;info->opt_do=opt_do;info->opt_version=p[pos-5];
                if(!response) {
                    unsigned sz=klass<512?512:klass;
                    info->udp_limit=(uint16_t)(sz>udp_reply_max?udp_reply_max:sz);
                }
                if(i+1==counts[2] && !p[pos-5] && (response || !ext_rcode))
                    info->final_opt_rdlen=pos-2;
                if(p[owner]!=0 || rdlen>n-pos || !dns_opt_options(p,pos,pos+rdlen)) return DNS_FORMERR;
            } else if(rdlen>n-pos || !dns_rr_names(p,pos,pos+rdlen,type,&names)) return DNS_FORMERR;
            pos+=rdlen;
        }
    }
    if(pos!=n) return DNS_FORMERR;
    if(response) {
        if(info->has_opt && !request->has_opt) return DNS_FORMERR;
        /* An upstream error or TC reply can omit the original question. */
        if(!questions && request->qname_len && !(p[2]&0x02) &&
           !(p[3]&0x0f) && !info->opt_ext_rcode) return DNS_FORMERR;
    }
    return transfer?DNS_NOTIMP:DNS_OK;
}

typedef struct Client Client;
typedef struct Query Query;
typedef struct {struct sockaddr_storage peer;dnsp_socklen_t peer_len;UdpLocal local;uint16_t id;uint64_t deadline_ms,started_ms;} UdpWaiter;
typedef struct {
    size_t count;
    uint16_t offset[CACHE_MAX_ANSWERS];
    uint32_t min_ttl;
    bool negative;
} CacheTtls;
/* Canonical question: flags, QTYPE and the lowercased QNAME. */
typedef struct {
    size_t len;
    uint32_t hash;
    unsigned char bytes[CACHE_MAX_KEY];
} CacheKey;
typedef struct {
    size_t key_len,reply_len;
    uint64_t received_ms,age_ms,expires_ms,used_ms;
    CacheTtls ttls;
    unsigned char key[CACHE_MAX_KEY],reply[CACHE_MAX_REPLY];
} CacheEntry;
typedef struct {
    uint32_t age,max_age;
    time_t date;
    bool age_seen,date_seen,blocked;
} CacheHeaders;
typedef struct {
    const char *url;
    char *host,*port;
    struct curl_slist *bootstrap;
    bool loopback_http;
    uint64_t requests,replies,failures;
} Upstream;
/* A completed reply waiting to be written; data includes the 2-byte length. */
typedef struct OutFrame OutFrame;
struct OutFrame {
    OutFrame *next;
    size_t len;
    unsigned rcode;
    bool satisfies_query;
    uint64_t started_ms;
    unsigned char data[];
};
struct Client {
    dnsp_socket_t fd;size_t have,need,sent;
    struct sockaddr_storage source;
    unsigned char length[2];
    unsigned char *in;
    OutFrame *out_head,*out_tail;size_t out_count;uint64_t out_enqueued;
    unsigned inflight;uint16_t inflight_id[TCP_MAX_PIPELINE];
    bool read_eof;uint64_t generation,queries_started;
    uint64_t idle_since_ms,frame_deadline,write_deadline,query_started_ms;
};
struct Query {
    CURL *easy;
    unsigned char *request,*response;
    size_t req_len,resp_len,resp_cap,padded_len,wire_copy_len;
    Upstream *upstream;
    uint64_t failover_deadline_ms,attempt_deadline_ms,attempt_started_ms;
    uint64_t started_ms,hedge_at_ms;
    Query *hedge_peer;
    bool hedge_secondary,hedge_launched;
    DnsInfo info;
    struct sockaddr_storage peer;dnsp_socklen_t peer_len;
    struct sockaddr_storage source; /* client address for per-source accounting, also for TCP */
    UdpLocal udp_local;
    Client *client;uint64_t generation;dnsp_socket_t udp_fd;uint16_t client_id;
    bool shareable_udp,added_padding,retried_stale,zero_upstream_id;
    size_t udp_waiter_count;
    UdpWaiter udp_waiters[MAX_UDP_WAITERS];
    CacheKey cache_key; /* len==0: not cacheable */
    CacheHeaders cache_headers;
    Query *next;
};
typedef struct { curl_socket_t fd;int action;uint64_t generation; } CurlSocket;
typedef enum { PHASE_QUEUE, PHASE_TLS, PHASE_FIRST_BYTE, PHASE_COUNT } TimingPhase;
static const char *const phase_labels[PHASE_COUNT]={"queue","tls","first_byte"};
enum { LATENCY_BUCKETS=14 };
static const double latency_bounds[LATENCY_BUCKETS]={
    .001,.0025,.005,.01,.025,.05,.1,.25,.5,1,2.5,5,10,60
};
enum { RCODE_BADVERS=6, RCODE_OTHER, RCODE_BUCKETS };
/* Why a query moved to the backup after its primary attempt failed. */
enum { FAILOVER_REASONS=3 };
static const char *const failover_labels[FAILOVER_REASONS]={"timeout","connect","transport"};
static size_t failover_reason(CURLcode code) {
    switch(code) {
        case CURLE_OPERATION_TIMEDOUT: return 0;
        case CURLE_COULDNT_RESOLVE_HOST:
        case CURLE_COULDNT_CONNECT: return 1;
        default: return 2; /* reset, empty or truncated reply, stream or QUIC error */
    }
}
/* The question types the cache accepts, in the order of the per-type counters. */
enum { CACHE_QTYPES=4 };
static const uint16_t cache_qtype_codes[CACHE_QTYPES]={1,28,64,65};
static const char *const cache_qtype_labels[CACHE_QTYPES]={"A","AAAA","SVCB","HTTPS"};
static size_t cache_qtype_index(uint16_t qtype) {
    for(size_t i=0;i<CACHE_QTYPES;i++) if(cache_qtype_codes[i]==qtype) return i;
    return 0; /* unreachable: cache_key_for() only accepts the four types */
}
static const char *const rcode_labels[RCODE_BUCKETS]={
    "NOERROR","FORMERR","SERVFAIL","NXDOMAIN","NOTIMP","REFUSED","BADVERS","OTHER"
};
typedef struct {uint64_t buckets[LATENCY_BUCKETS],count;double sum,max;} Histogram;
typedef struct {
    uint64_t udp_queries,tcp_queries,queries_satisfied,invalid_queries,overload,upstream_requests,
      upstream_ok,upstream_failed,upstream_timeouts,invalid_responses,
      truncated,requests_new_connections,requests_reused_connections,easy_handles_reused,
      http1,http2,http3,socket_callbacks,timer_callbacks,timer_fires,
      tcp_accepted,tcp_rejected_source,tcp_rejected_capacity,tcp_closed,tcp_keepalive_queries,tcp_pipeline_buffered,
      tcp_half_closes,tcp_idle_timeouts,tcp_io_timeouts,tcp_cancelled_upstream,cache_hits,cache_misses,
      cache_stale_served;
    uint64_t udp_queries_coalesced,client_rcodes[RCODE_BUCKETS];
    Histogram upstream_phase[PHASE_COUNT];
    Histogram client_latency[2],upstream_latency;
    uint64_t hedges_started,hedges_suppressed,hedges_cancelled,hedge_primary_wins,hedge_backup_wins;
    uint64_t edns_ecs_stripped,edns_cookies_stripped;
    uint64_t client_denied[2],source_limited[2]; /* index 0: UDP, 1: TCP */
    uint64_t cache_lookups[CACHE_QTYPES][2],cache_evictions[CACHE_QTYPES]; /* [type][0 miss, 1 hit] */
    uint64_t failovers[FAILOVER_REASONS];
} Metrics;
static Metrics metrics;
static uint64_t resolver_started_ms;
static Query *active;
static size_t active_count;
static CURLM *multi;
static CURL *idle_easies[MAX_IDLE_EASIES];
static size_t idle_easy_count;
static Upstream primary,backup;
static bool edns_padding,doh_zero_id,forward_ecs;
static long upstream_http_version=CURL_HTTP_VERSION_1_1;
static struct curl_slist *doh_headers;
static const char *ca_file; /* custom CA bundle for upstream TLS verification */
static Client clients[MAX_CLIENTS];
static CurlSocket curl_sockets[MAX_CURL_SOCKETS];
static size_t curl_socket_count;
static uint64_t curl_socket_generation;
static int64_t curl_deadline=-1;
static uint64_t tcp_idle_ms=TCP_IDLE_MS,tcp_io_ms=TCP_IO_MS;
static size_t tcp_max_per_source=TCP_MAX_PER_SOURCE;
/* Client allow-list: empty means every source is served. */
enum { MAX_ALLOW_CLIENTS=64 };
typedef struct {int family;unsigned char addr[16];unsigned prefix;} ClientNet;
static ClientNet allow_nets[MAX_ALLOW_CLIENTS];
static size_t allow_net_count;
/* One source may hold at most three quarters of the shared request slots. */
static size_t source_inflight_limit=MAX_ACTIVE*3/4;
static void mask_prefix(unsigned char *addr,size_t len,unsigned prefix) {
    for(size_t i=0;i<len;i++) {
        unsigned keep=prefix>=8?8:prefix;
        prefix-=keep;
        addr[i]&=keep?(unsigned char)(0xffu<<(8-keep)):0;
    }
}
/* Accepts "ADDRESS" or "ADDRESS/PREFIX" for IPv4 and IPv6; host bits are cleared. */
static bool parse_client_net(const char *text,ClientNet *net) {
    char host[INET6_ADDRSTRLEN+1];
    const char *slash=strchr(text,'/');
    size_t len=slash?(size_t)(slash-text):strlen(text);
    if(!len || len>=sizeof(host)) return false;
    memcpy(host,text,len);host[len]=0;
    memset(net,0,sizeof(*net));
    unsigned limit;
    if(strchr(host,':')) {
        struct in6_addr addr;
        if(strchr(host,'%') || inet_pton(AF_INET6,host,&addr)!=1) return false;
        net->family=AF_INET6;memcpy(net->addr,&addr,16);limit=128;
    } else {
        struct in_addr addr;
        if(inet_pton(AF_INET,host,&addr)!=1) return false;
        net->family=AF_INET;memcpy(net->addr,&addr,4);limit=32;
    }
    net->prefix=limit;
    if(slash) {
        const char *digits=slash+1;
        size_t count=strlen(digits);
        if(!count || count>3) return false;
        unsigned value=0;
        for(size_t i=0;i<count;i++) {
            if(digits[i]<'0' || digits[i]>'9') return false;
            value=value*10+(unsigned)(digits[i]-'0');
        }
        if(value>limit) return false;
        net->prefix=value;
    }
    mask_prefix(net->addr,net->family==AF_INET?4:16,net->prefix);
    return true;
}
static bool client_allowed(const struct sockaddr_storage *peer) {
    if(!allow_net_count) return true;
    int family=peer->ss_family;
    const unsigned char *addr;
    if(family==AF_INET) addr=(const unsigned char*)&((const struct sockaddr_in*)peer)->sin_addr;
    else if(family==AF_INET6) {
        const struct in6_addr *a6=&((const struct sockaddr_in6*)peer)->sin6_addr;
        if(IN6_IS_ADDR_V4MAPPED(a6)) {family=AF_INET;addr=a6->s6_addr+12;}
        else addr=a6->s6_addr;
    } else return false;
    size_t len=family==AF_INET?4:16;
    for(size_t i=0;i<allow_net_count;i++) {
        if(allow_nets[i].family!=family) continue;
        unsigned char probe[16];
        memcpy(probe,addr,len);
        mask_prefix(probe,len,allow_nets[i].prefix);
        if(!memcmp(probe,allow_nets[i].addr,len)) return true;
    }
    return false;
}
static long doh_connect_ms=DOH_CONNECT_MS,doh_timeout_ms=DOH_TIMEOUT_MS;
static long upstream_hedge_ms;
static long failover_primary_share=50;
static CacheEntry *answer_cache;
static size_t cache_entries;
static uint64_t serve_stale_ms; /* 0: expired entries are never served */
static PolicyConfig policy_config;
static Policy *domain_policy;
static PolicyWorker policy_worker;
static uint64_t policy_reload_ms=5000,policy_next_check;
static uint64_t policy_blocked_queries,policy_blocked_aliases,policy_reload_ok,policy_reload_failed;
typedef enum { BLOCK_REFUSED, BLOCK_NXDOMAIN, BLOCK_NODATA, BLOCK_NULL } BlockMode;
static BlockMode block_mode;

/* Inspect only aliases reachable from the question, never unrelated records in
 * authority/additional sections. A bounded graph also covers DNAME synthesis
 * and HTTPS/SVCB targets (including endpoints with address hints). */
enum { POLICY_ALIAS_MAX=128 };
typedef struct {
    unsigned char owner[256],target[256];
    size_t owner_len,target_len;
    bool dname;
} PolicyAlias;
static int policy_aliases(const unsigned char *wire,size_t length,const DnsInfo *request,
                          const DnsInfo *response) {
    if(!domain_policy || !domain_policy->deny.count ||
       (request->qclass!=1 && request->qclass!=255) || !request->qname_len) return 0;
    PolicyAlias *aliases=NULL;
    size_t count=0,pos=response->question_end;
    DnsNames names={.remaining_pointers=length};
    int result=-1;
    for(size_t i=0;i<be16(wire+6);i++) {
        PolicyAlias entry={0};
        if(!dns_name(wire,length,&pos,entry.owner,&entry.owner_len,true,&names) || length-pos<10) goto done;
        uint16_t type=be16(wire+pos),klass=be16(wire+pos+2),rdlen=be16(wire+pos+8);
        pos+=10;
        if(rdlen>length-pos) goto done;
        size_t end=pos+rdlen;
        if(klass==1 && (type==5 || type==39 || type==64 || type==65)) {
            if(type==64 || type==65) {if(end-pos<3) goto done;pos+=2;}
            if(!dns_name(wire,end,&pos,entry.target,&entry.target_len,type==5,&names)) goto done;
            if((type==5 || type==39) && pos!=end) goto done;
            entry.dname=type==39;
            if(count==POLICY_ALIAS_MAX) goto done;
            if(!aliases && !(aliases=malloc(POLICY_ALIAS_MAX*sizeof(*aliases)))) goto done;
            aliases[count++]=entry;
        }
        pos=end;
    }
    if(!count) {result=0;goto done;}
    unsigned char reachable[POLICY_ALIAS_MAX+1][256];
    size_t lengths[POLICY_ALIAS_MAX+1],used=1;
    memcpy(reachable[0],request->qname,request->qname_len);lengths[0]=request->qname_len;
    for(size_t current=0;current<used;current++) {
        for(size_t i=0;i<count;i++) {
            const PolicyAlias *alias=&aliases[i];
            size_t prefix=0;
            if(alias->dname) {
                size_t offset=0;
                while(offset<lengths[current] && reachable[current][offset]) {
                    offset+=1+reachable[current][offset];
                    if(offset<lengths[current] && lengths[current]-offset==alias->owner_len &&
                       !memcmp(reachable[current]+offset,alias->owner,alias->owner_len)) {prefix=offset;break;}
                }
                if(!prefix) continue; /* DNAME does not redirect its owner. */
            } else if(lengths[current]!=alias->owner_len ||
                      memcmp(reachable[current],alias->owner,alias->owner_len)) continue;
            if(alias->target_len==1 && !alias->dname) continue; /* SVCB '.' is not a new name. */
            size_t n=prefix+alias->target_len;
            if(n>255) goto done;
            unsigned char target[256];
            memcpy(target,reachable[current],prefix);memcpy(target+prefix,alias->target,alias->target_len);
            if(policy_blocked(domain_policy,target,n)) {result=1;goto done;}
            bool seen=false;
            for(size_t j=0;j<used;j++) if(lengths[j]==n && !memcmp(reachable[j],target,n)) {seen=true;break;}
            if(!seen) {
                if(used==POLICY_ALIAS_MAX+1) goto done;
                memcpy(reachable[used],target,n);lengths[used++]=n;
            }
        }
    }
    result=0;
done:
    free(aliases);return result;
}
static bool policy_query_blocked(const DnsInfo *info) {
    /* QCLASS ANY can return IN data too; it must not bypass Internet policy. */
    return (info->qclass==1 || info->qclass==255) && policy_blocked(domain_policy,info->qname,info->qname_len);
}
static void policy_tick(uint64_t now) {
    if(!domain_policy) return;
    if(policy_worker.running && atomic_load_explicit(&policy_worker.done,memory_order_acquire)) {
        policy_worker_join(&policy_worker);
        if(policy_worker.changed) {
            if(policy_worker.candidate) {
                Policy *old=domain_policy;
                domain_policy=policy_worker.candidate;policy_worker.candidate=NULL;
                domain_policy->generation=old->generation+1;domain_policy->loaded_ms=dnsp_clock_ms(true);
                /* Completions also inspect the current policy before storing. */
                if(answer_cache) memset(answer_cache,0,cache_entries*sizeof(*answer_cache));
                policy_free(old);policy_reload_ok++;
                fprintf(stderr,"level=info event=blocklist_reload generation=%" PRIu64 " deny=%zu allow=%zu bytes=%zu\n",
                    domain_policy->generation,domain_policy->deny.count,domain_policy->allow.count,domain_policy->bytes);
            } else {
                policy_reload_failed++;
                fprintf(stderr,"level=warning event=blocklist_reload_failed message=%s\n",policy_worker.error);
            }
        }
        policy_next_check=now+policy_reload_ms;
    }
    if(policy_worker.running) return;
    bool forced=atomic_exchange_explicit(&reload_requested,false,memory_order_relaxed);
    if(!forced && (!policy_reload_ms || now<policy_next_check)) return;
    policy_next_check=now+policy_reload_ms;
    if(!policy_worker_start(&policy_worker,&policy_config,domain_policy,forced)) {
        policy_reload_failed++;
        fprintf(stderr,"level=warning event=blocklist_reload_failed message=thread_creation\n");
    }
}

/* Response space includes a fixed-cardinality set of latency buckets. */
enum { METRICS_BODY_MAX=32768, METRICS_HEADER_MAX=1024 };
typedef struct {
    dnsp_socket_t fd;uint64_t generation,last_ms;
    char request[512];size_t have;
    char reply[METRICS_BODY_MAX+METRICS_HEADER_MAX];size_t reply_len,sent;
} MetricClient;
static MetricClient metric_clients[MAX_METRICS_CLIENTS];

typedef enum {
    LOG_CAPACITY,LOG_SETUP,LOG_TIMEOUT,LOG_TRANSPORT,LOG_STATUS,LOG_CONTENT,LOG_DNS,
    LOG_TCP_BUFFER,LOG_SOURCE,LOG_COUNT
} Failure;
static void log_failure(Failure event,bool tcp,CURLcode code,long status,
                        const Upstream *endpoint,long proxy_status) {
    static const char *const names[LOG_COUNT]={
        "capacity","upstream_setup","upstream_timeout","upstream_transport",
        "upstream_http_status","upstream_content_type","upstream_dns_response","tcp_buffer_allocation",
        "source_inflight_limit"
    };
    static const char *const roles[]={"none","primary","backup"};
    static struct {uint64_t next,suppressed;} rate[LOG_COUNT][3];
    size_t role=endpoint==&primary?1:endpoint==&backup?2:0;
    uint64_t now=clock_ms();
    if(now<rate[event][role].next) {rate[event][role].suppressed++;return;}
    fprintf(stderr,"level=warning event=%s transport=%s curl_code=%d http_status=%ld"
            " upstream=%s proxy_connect_status=%ld suppressed=%llu\n",
            names[event],tcp?"tcp":"udp",(int)code,status,roles[role],proxy_status,
            (unsigned long long)rate[event][role].suppressed);
    rate[event][role].next=now+10000;
    rate[event][role].suppressed=0;
}
static long select_http_version(int features,unsigned version_num,bool prefer_h3) {
    if(prefer_h3) {
        /* HTTP/3 raced with a TCP fallback starting in libcurl 7.88.0. */
        if(version_num<0x075800) return CURL_HTTP_VERSION_NONE;
#if LIBCURL_VERSION_NUM >= 0x074200 /* 7.66.0 */
        if(features&CURL_VERSION_HTTP3) return CURL_HTTP_VERSION_3;
#endif
        return CURL_HTTP_VERSION_NONE;
    }
    return features&CURL_VERSION_HTTP2?CURL_HTTP_VERSION_2TLS:CURL_HTTP_VERSION_1_1;
}

static bool init_curl(void) {
    CURLcode code=curl_global_init(CURL_GLOBAL_DEFAULT);
    if(code==CURLE_OK) return true;
    fprintf(stderr,"level=error event=curl_global_init code=%d\n",(int)code);
    return false;
}

static int show_version(void) {
    if(!init_curl()) return 1;
    const curl_version_info_data *info=curl_version_info(CURLVERSION_NOW);
    int features=info?info->features:0;
    bool http3=false;
#ifdef CURL_VERSION_HTTP3
    http3=(features&CURL_VERSION_HTTP3)!=0;
#endif
    printf("dnsp-modern %s\nlibcurl_build=%s\nlibcurl_runtime=%s\n"
           "tls_backend=%s\nhttp2=%s\nhttp3=%s\nprefer_h3=%s\n",
           DNSP_VERSION,LIBCURL_VERSION,info?info->version:"unknown",
           info && info->ssl_version?info->ssl_version:"none",
           features&CURL_VERSION_HTTP2?"yes":"no",http3?"yes":"no",
           select_http_version(features,info?info->version_num:0,true)!=CURL_HTTP_VERSION_NONE?"yes":"no");
    curl_global_cleanup();
    return 0;
}

static int on_curl_socket(CURL *easy,curl_socket_t fd,int what,void *user,void *socketp) {
    (void)easy;(void)user;(void)socketp;
    metrics.socket_callbacks++;
    size_t i=0;
    while(i<curl_socket_count && curl_sockets[i].fd!=fd) i++;
    if(what==CURL_POLL_REMOVE) {
        if(i<curl_socket_count) curl_sockets[i]=curl_sockets[--curl_socket_count];
        return 0;
    }
    if(i==curl_socket_count) {
        if(curl_socket_count==MAX_CURL_SOCKETS) return -1;
        curl_socket_count++;
    } else if(curl_sockets[i].action==what) return 0;
    curl_sockets[i]=(CurlSocket){.fd=fd,.action=what,.generation=++curl_socket_generation};
    return 0;
}
static int curl_timer_callback(CURLM *m,long timeout_ms,void *user) {
    (void)m;(void)user;
    metrics.timer_callbacks++;
    curl_deadline=timeout_ms<0?-1:(int64_t)clock_ms()+timeout_ms;
    return 0;
}
static bool curl_socket_still_watched(curl_socket_t fd,uint64_t generation) {
    for(size_t i=0;i<curl_socket_count;i++)
        if(curl_sockets[i].fd==fd) return curl_sockets[i].generation==generation;
    return false;
}
static size_t collect(char *p,size_t sz,size_t nm,void *arg) {
    Query *q=arg;
    if(nm && sz>SIZE_MAX/nm) return 0;
    size_t n=sz*nm;
    if(!n || n>TCP_MAX-q->resp_len) return 0;
    if(q->resp_len+n>q->resp_cap) {
        size_t cap=q->resp_cap?q->resp_cap:512;
        while(cap<q->resp_len+n) cap*=2;
        if(cap>TCP_MAX) cap=TCP_MAX;
        void *newp=realloc(q->response,cap);
        if(!newp) return 0;
        q->response=newp;q->resp_cap=cap;
    }
    memcpy(q->response+q->resp_len,p,n);q->resp_len+=n;
    return n;
}
static CURL *acquire_easy(void) {
    if(!idle_easy_count) return curl_easy_init();
    metrics.easy_handles_reused++;
    return idle_easies[--idle_easy_count];
}
static void recycle_easy(CURL *easy) {
    if(idle_easy_count==MAX_IDLE_EASIES) {
        curl_easy_cleanup(easy);
        return;
    }
    /* Clear request pointers and callbacks before their Query is freed. */
    curl_easy_reset(easy);
    idle_easies[idle_easy_count++]=easy;
}
static void detach_query(Query *q) {
    Query **it=&active;
    while(*it && *it!=q) it=&(*it)->next;
    if(*it) {*it=q->next;active_count--;}
    if(q->easy) {
        if(curl_multi_remove_handle(multi,q->easy)==CURLM_OK) recycle_easy(q->easy);
        else curl_easy_cleanup(q->easy);
        q->easy=NULL;
    }
}
static void free_query(Query *q) {
    if(q->hedge_peer) q->hedge_peer->hedge_peer=NULL;
    free(q->request);free(q->response);free(q);
}
static void observe_latency(Histogram *hist,double seconds) {
    if(seconds<0) seconds=0;
    hist->count++;hist->sum+=seconds;
    if(seconds>hist->max) hist->max=seconds;
    for(size_t i=0;i<LATENCY_BUCKETS;i++) if(seconds<=latency_bounds[i]) hist->buckets[i]++;
}
static void record_client_reply(uint64_t started_ms,bool tcp,bool satisfied,unsigned bucket) {
    metrics.client_rcodes[bucket]++;
    if(satisfied) metrics.queries_satisfied++;
    uint64_t now=clock_ms();
    if(started_ms && now>=started_ms)
        observe_latency(&metrics.client_latency[tcp?1:0],(double)(now-started_ms)/1000.0);
}
static void remove_query(Query *q) {
    detach_query(q);
    free_query(q);
}
static void close_client(Client *c) {
    uint64_t gen=c->generation;
    Query *q=active;
    while(q) {
        Query *next=q->next;
        if(q->client==c && q->generation==gen) {
            metrics.tcp_cancelled_upstream++;
            remove_query(q);
        }
        q=next;
    }
    if(c->fd!=DNSP_BAD_SOCKET) {dnsp_close(c->fd);metrics.tcp_closed++;}
    free(c->in);c->in=NULL;
    while(c->out_head) {OutFrame *next=c->out_head->next;free(c->out_head);c->out_head=next;}
    c->out_tail=NULL;c->out_count=0;c->inflight=0;
    c->fd=DNSP_BAD_SOCKET;c->have=c->need=c->sent=0;
    c->read_eof=false;c->generation++;c->queries_started=0;
    c->frame_deadline=c->write_deadline=0;
    c->query_started_ms=0;
}
static bool tcp_id_outstanding(const Client *c,uint16_t id) {
    for(unsigned i=0;i<c->inflight;i++) if(c->inflight_id[i]==id) return true;
    for(const OutFrame *f=c->out_head;f;f=f->next) if(be16(f->data+2)==id) return true;
    return false;
}
static void tcp_track(Client *c,uint16_t id) {
    if(c->inflight<TCP_MAX_PIPELINE) c->inflight_id[c->inflight++]=id;
}
static void tcp_untrack(Client *c,uint16_t id) {
    for(unsigned i=0;i<c->inflight;i++) if(c->inflight_id[i]==id) {
        c->inflight_id[i]=c->inflight_id[--c->inflight];
        return;
    }
}
static void reply_dns(Query *q,const unsigned char *p,size_t n,unsigned ext_rcode,bool satisfies_query) {
    unsigned rcode=(ext_rcode<<4)|(p[3]&15);
    unsigned bucket=rcode<=5?rcode:(rcode==16?RCODE_BADVERS:RCODE_OTHER);
    if(q->client) {
        Client *c=q->client;
        if(c->fd!=DNSP_BAD_SOCKET && c->generation==q->generation) {
            OutFrame *frame=malloc(sizeof(*frame)+n+2);
            if(!frame) {
                log_failure(LOG_TCP_BUFFER,true,CURLE_OUT_OF_MEMORY,0,NULL,0);
                return;
            }
            frame->next=NULL;frame->len=n+2;
            frame->data[0]=(unsigned char)(n>>8);frame->data[1]=(unsigned char)n;
            memcpy(frame->data+2,p,n);
            frame->rcode=bucket;
            frame->satisfies_query=satisfies_query;
            frame->started_ms=q->started_ms;
            if(c->out_tail) c->out_tail->next=frame;
            else {c->out_head=frame;c->sent=0;c->write_deadline=clock_ms()+tcp_io_ms;}
            c->out_tail=frame;c->out_count++;c->out_enqueued++;
        }
    } else {
        dnsp_ssize_t written=dnsp_send_udp(q->udp_fd,(const struct sockaddr*)&q->peer,q->peer_len,
                                          NULL,0,p,n,q->udp_local);
        if(written==(dnsp_ssize_t)n) record_client_reply(q->started_ms,false,satisfies_query,bucket);
        for(size_t i=0;i<q->udp_waiter_count;i++) {
            UdpWaiter *waiter=&q->udp_waiters[i];
            unsigned char id[]={ (unsigned char)(waiter->id>>8),(unsigned char)waiter->id };
            written=dnsp_send_udp(q->udp_fd,(const struct sockaddr*)&waiter->peer,waiter->peer_len,
                                  id,sizeof(id),p+2,n-2,waiter->local);
            if(written==(dnsp_ssize_t)n) record_client_reply(waiter->started_ms,false,satisfies_query,bucket);
        }
    }
}
static size_t append_local_opt(const Query *q,unsigned char *p,size_t n,unsigned char ext_rcode) {
    if(!q->info.has_opt) return n;
    unsigned char opt[DNS_OPT_SIZE]={
        0,0,41, UDP_REPLY_MAX>>8,UDP_REPLY_MAX&0xff, ext_rcode,0, q->info.opt_do?0x80:0,0, 0,0
    };
    p[11]=1; /* The local OPT is the only additional record. */
    memcpy(p+n,opt,sizeof(opt));
    return n+sizeof(opt);
}
static void send_error(Query *q,const unsigned char *request,unsigned char rcode) {
    size_t length=q->info.question_end;
    if(length<DNS_HEADER || length>q->req_len) return;
    unsigned char p[512];
    if(length>sizeof(p)-DNS_OPT_SIZE) return;
    memcpy(p,request,length);
    p[2]=(unsigned char)((p[2]&0x79)|0x80); /* QR=1, clear TC/AA */
    p[3]=(unsigned char)((p[3]&0x10)|(rcode&0x0f));
    if(length==DNS_HEADER) p[4]=p[5]=0;
    memset(p+6,0,6);
    reply_dns(q,p,append_local_opt(q,p,length,0),0,false);
}
static void send_policy_block(Query *q,const unsigned char *request,bool alias) {
    size_t n=q->info.question_end;
    unsigned char p[512];
    if(n<DNS_HEADER || n>q->req_len || n>sizeof(p)-64) return;
    memcpy(p,request,n);
    p[2]=(unsigned char)((p[2]&0x79)|0x80); /* QR, original RD/opcode; no AA/TC. */
    p[3]=(unsigned char)((p[3]&0x10)|0x80); /* CD/RA; never assert AD. */
    memset(p+6,0,6);
    if(q->info.has_opt && q->info.opt_version) {
        /* RFC 6891: negotiate EDNS(0), even when the name is locally denied. */
        reply_dns(q,p,append_local_opt(q,p,n,1),1,false);return;
    }
    if(block_mode==BLOCK_REFUSED) p[3]|=5;
    else if(block_mode==BLOCK_NXDOMAIN) p[3]|=3;
    else if(block_mode==BLOCK_NULL && (q->info.qtype==1 || q->info.qtype==28)) {
        size_t size=q->info.qtype==1?4:16;
        unsigned char rr[12]={0xc0,0x0c,0,0,0,1,0,0,0,0,0,0};
        rr[3]=(unsigned char)q->info.qtype;rr[11]=(unsigned char)size;
        memcpy(p+n,rr,sizeof(rr));n+=sizeof(rr);
        memset(p+n,0,size);n+=size;p[7]=1; /* TTL zero, no fabricated signatures/SOA. */
    }
    n=append_local_opt(q,p,n,0);
    if(q->info.has_opt) {
        p[n-1]=6; /* OPT RDLEN: EDE option header and two-byte INFO-CODE. */
        static const unsigned char ede[]={0,15,0,2,0,15}; /* RFC 8914: Blocked. */
        memcpy(p+n,ede,sizeof(ede));n+=sizeof(ede);
    }
    policy_blocked_queries+=1+q->udp_waiter_count;
    if(alias) policy_blocked_aliases+=1+q->udp_waiter_count;
    reply_dns(q,p,n,0,false);
}
static void send_truncated(Query *q,const DnsInfo *response) {
    size_t n=q->info.question_end;
    unsigned char p[512];
    if(n>sizeof(p)-DNS_OPT_SIZE) {send_error(q,q->request,2);return;}
    memcpy(p,q->response,DNS_HEADER);
    p[2]|=0x02; /* TC: client can retry over TCP */
    p[3]&=(unsigned char)~0x20; /* no AD claim in a synthetic reply */
    p[4]=0;p[5]=n>DNS_HEADER;
    memset(p+6,0,6);
    memcpy(p+DNS_HEADER,q->request+DNS_HEADER,n-DNS_HEADER);
    reply_dns(q,p,append_local_opt(q,p,n,response->opt_ext_rcode),q->info.has_opt?response->opt_ext_rcode:0,false);
    metrics.truncated++;
}
static bool dns_content_type(const char *type) {
    static const char media[]="application/dns-message";
    if(!type || strncasecmp(type,media,sizeof(media)-1)!=0) return false;
    type+=sizeof(media)-1;
    type+=strspn(type," \t");
    return *type==0 || *type==';';
}

/* Cache keys are canonical, not wire-exact: the ID, QNAME case and the EDNS UDP
 * payload size are ignored, since none of them changes the upstream answer. The
 * AD flag and the presence of an OPT record stay in the key because both are
 * reflected in the reply. */
static bool cache_empty_opt(const unsigned char *p,size_t n) {
    return n==DNS_OPT_SIZE && p[0]==0 && be16(p+1)==41 && be32(p+5)==0 && be16(p+9)==0;
}
static bool address_type(uint16_t type) { return type==1 || type==28; }
static bool binding_type(uint16_t type) { return type==64 || type==65; }
static bool plain_query(const unsigned char *p,const DnsInfo *info) {
    return be16(p+4)==1 && info->qclass==1 && p[2]==1 && !(p[3]&~0x20);
}
static bool cache_key_for(const unsigned char *p,size_t n,const DnsInfo *info,CacheKey *key) {
    key->len=0;
    if(!cache_entries || n>CACHE_MAX_QUERY || !plain_query(p,info) ||
       !(address_type(info->qtype) || binding_type(info->qtype))) return false;
    uint16_t additional=be16(p+10);
    if(additional && (additional!=1 || !cache_empty_opt(p+info->question_end,n-info->question_end))) return false;
    unsigned char *k=key->bytes;
    k[0]=(unsigned char)(((p[3]&0x20)?1:0)|(additional?2:0));
    k[1]=(unsigned char)(info->qtype>>8);k[2]=(unsigned char)info->qtype;
    memcpy(k+3,info->qname,info->qname_len); /* already lowercased by dns_name() */
    key->len=3+info->qname_len;
    uint32_t hash=2166136261u;
    for(size_t i=0;i<key->len;i++) hash=(hash^k[i])*16777619u;
    key->hash=hash;
    return true;
}
static bool cache_entry_live(const CacheEntry *entry,uint64_t now) {
    return entry->key_len && now>=entry->received_ms && now<entry->expires_ms;
}
/* Live, or expired but still inside the --serve-stale window. */
static bool cache_entry_retained(const CacheEntry *entry,uint64_t now) {
    return entry->key_len && now>=entry->received_ms && now<entry->expires_ms+serve_stale_ms;
}
/* A key maps to one set of CACHE_WAYS adjacent entries. */
static CacheEntry *cache_set_for(const CacheKey *key,size_t *ways) {
    size_t sets=(cache_entries+CACHE_WAYS-1)/CACHE_WAYS;
    size_t first=(size_t)(key->hash%sets)*CACHE_WAYS;
    *ways=cache_entries-first<CACHE_WAYS?cache_entries-first:CACHE_WAYS;
    return &answer_cache[first];
}
static bool cache_entry_matches(const CacheEntry *entry,const CacheKey *key) {
    return entry->key_len==key->len && memcmp(entry->key,key->bytes,key->len)==0;
}
/* The matching entry while it is live or, with --serve-stale, recently expired. */
static CacheEntry *cache_find_retained(const CacheKey *key,uint64_t now) {
    size_t ways;
    CacheEntry *set=cache_set_for(key,&ways);
    for(size_t i=0;i<ways;i++)
        if(cache_entry_retained(&set[i],now) && cache_entry_matches(&set[i],key)) return &set[i];
    return NULL;
}
static CacheEntry *cache_find(const CacheKey *key,uint64_t now) {
    size_t ways;
    CacheEntry *set=cache_set_for(key,&ways);
    for(size_t i=0;i<ways;i++)
        if(cache_entry_live(&set[i],now) && cache_entry_matches(&set[i],key)) return &set[i];
    return NULL;
}
/* Reuse the way holding this key, else a free way or one past its stale window,
 * else evict the least recently used one. */
static CacheEntry *cache_victim(const CacheKey *key,uint64_t now) {
    size_t ways;
    CacheEntry *set=cache_set_for(key,&ways),*victim=NULL;
    for(size_t i=0;i<ways;i++) {
        CacheEntry *entry=&set[i];
        if(entry->key_len && cache_entry_matches(entry,key)) return entry;
        if(!victim) {victim=entry;continue;}
        if(!cache_entry_retained(victim,now)) continue; /* a free way is already chosen */
        if(!cache_entry_retained(entry,now) || entry->used_ms<victim->used_ms) victim=entry;
    }
    return victim;
}
static bool span_is(const char *p,size_t n,const char *literal) {
    return n==strlen(literal) && strncasecmp(p,literal,n)==0;
}
static bool header_uint(const char *p,size_t n,uint32_t *result) {
    uint32_t value=0;
    if(!n) return false;
    for(size_t i=0;i<n;i++) {
        if(p[i]<'0' || p[i]>'9') return false;
        unsigned digit=(unsigned)(p[i]-'0');
        if(value>(UINT32_MAX-digit)/10u) return false;
        value=value*10u+digit;
    }
    *result=value;
    return true;
}
static void cache_control(CacheHeaders *headers,const char *p,const char *end) {
    if(p==end) headers->blocked=true;
    while(p<end) {
        const char *comma=memchr(p,',',(size_t)(end-p));
        const char *last=comma?comma:end;
        while(p<last && (*p==' ' || *p=='\t')) p++;
        while(last>p && (last[-1]==' ' || last[-1]=='\t')) last--;
        size_t len=(size_t)(last-p),prefix=0;
        if(len>8 && strncasecmp(p,"max-age=",8)==0) prefix=8;
        else if(len>9 && strncasecmp(p,"s-maxage=",9)==0) prefix=9;
        uint32_t limit;
        if(prefix && header_uint(p+prefix,len-prefix,&limit)) {
            if(limit<headers->max_age) headers->max_age=limit;
        } else if(!span_is(p,len,"public")) {
            /* Includes no-store, no-cache, private and unsupported directives. */
            headers->blocked=true;
        }
        p=comma?comma+1:end;
    }
}
static size_t collect_doh_header(char *p,size_t size,size_t count,void *arg) {
    Query *q=arg;
    CacheHeaders *headers=&q->cache_headers;
    size_t n=size*count; /* libcurl supplies size=1 for header callbacks. */
    if(n>=5 && memcmp(p,"HTTP/",5)==0) {
        *headers=(CacheHeaders){.max_age=UINT32_MAX};
        return n; /* Replace interim or proxy header blocks. */
    }
    const char *colon=memchr(p,':',n);
    if(!colon) return n;
    size_t name_len=(size_t)(colon-p);
    const char *value=colon+1,*end=p+n;
    while(value<end && (*value==' ' || *value=='\t')) value++;
    while(end>value && (end[-1]=='\r' || end[-1]=='\n' || end[-1]==' ' || end[-1]=='\t')) end--;
    size_t len=(size_t)(end-value);
    if(span_is(p,name_len,"Age")) {
        if(headers->age_seen || !header_uint(value,len,&headers->age)) headers->blocked=true;
        headers->age_seen=true;
    } else if(span_is(p,name_len,"Cache-Control")) cache_control(headers,value,end);
    else if(span_is(p,name_len,"Date")) {
        char date[64];
        if(headers->date_seen || len>=sizeof(date)) headers->blocked=true;
        else {
            memcpy(date,value,len);date[len]=0;
            headers->date=curl_getdate(date,NULL);
            if(headers->date==(time_t)-1) headers->blocked=true;
        }
        headers->date_seen=true;
    } else if(span_is(p,name_len,"Vary")) {
        /* Every upstream request sends the same application/dns-message Accept. */
        if(!span_is(value,len,"Accept")) headers->blocked=true;
    } else if(span_is(p,name_len,"Expires") || span_is(p,name_len,"Pragma") ||
              span_is(p,name_len,"Set-Cookie")) headers->blocked=true;
    return n;
}
/* SVCB/HTTPS TargetName is uncompressed. Parameters are length-delimited
 * and sorted by key, including keys the relay does not interpret (RFC 9460). */
static bool cache_binding(const unsigned char *p,size_t start,size_t end,DnsNames *names) {
    if(end-start<3) return false;
    size_t pos=start+2,name_len;
    unsigned char target[256];
    if(!dns_name(p,end,&pos,target,&name_len,false,names)) return false;
    int previous=-1;
    while(pos<end) {
        if(end-pos<4) return false;
        int key=be16(p+pos);
        size_t len=be16(p+pos+2);
        if(key<=previous || key==65535 || len>end-pos-4) return false;
        previous=key;
        pos+=4+len;
    }
    return true;
}
static bool cache_end(const unsigned char *p,size_t n,size_t pos) {
    return pos==n || (be16(p+10)==1 && cache_empty_opt(p+pos,n-pos));
}
static bool cache_negative(const unsigned char *p,size_t n,const DnsInfo *info,CacheTtls *ttls) {
    /* Only a direct NXDOMAIN/NODATA with the enclosing zone's sole IN SOA.
     * Referrals, aliases, signatures and extra data stay on the forwarding path. */
    size_t pos=info->question_end,zone_len;
    unsigned char zone[256];
    DnsNames names={.remaining_pointers=n};
    if(be16(p+8)!=1 || !dns_name(p,n,&pos,zone,&zone_len,true,&names) || n-pos<10 ||
       be16(p+pos)!=6 || be16(p+pos+2)!=1) return false;
    size_t at=0;
    while(info->qname_len-at>zone_len) at+=1+info->qname[at];
    if(info->qname_len-at!=zone_len || memcmp(info->qname+at,zone,zone_len)) return false;
    size_t len=be16(p+pos+8);
    if(len<22 || len>n-pos-10 || !cache_end(p,n,pos+10+len)) return false;
    /* The envelope parser already verified the SOA names and its five integers. */
    uint32_t ttl=be32(p+pos+4),minimum=be32(p+pos+10+len-4);
    if(ttl>INT32_MAX || minimum>INT32_MAX) return false;
    *ttls=(CacheTtls){.count=1,.min_ttl=ttl<minimum?ttl:minimum,.negative=true};
    ttls->offset[0]=(uint16_t)(pos+4);
    return true;
}
static bool cache_ttls(const Query *q,const DnsInfo *info,CacheTtls *ttls) {
    const unsigned char *p=q->response;
    size_t n=q->resp_len,pos=info->question_end,answers=be16(p+6);
    unsigned rcode=p[3]&15;
    if(n>CACHE_MAX_REPLY || (p[2]&2) || info->opt_ext_rcode || be16(p+4)!=1 ||
       (rcode!=0 && rcode!=3) || answers>CACHE_MAX_ANSWERS) return false;
    if(!answers) return cache_negative(p,n,info,ttls);
    if(rcode || be16(p+8)) return false;
    *ttls=(CacheTtls){.count=answers,.min_ttl=UINT32_MAX};
    DnsNames names={.remaining_pointers=n};
    bool has_requested_type=false;
    for(size_t i=0;i<answers;i++) {
        unsigned char name[256];size_t name_len;
        if(!dns_name(p,n,&pos,name,&name_len,true,&names) || n-pos<10) return false;
        uint16_t type=be16(p+pos),rdlen=be16(p+pos+8);
        if(rdlen>n-pos-10 || be16(p+pos+2)!=1 || (type!=5 && type!=info->qtype)) return false;
        if(type==info->qtype) {
            if(address_type(type)) {
                if(rdlen!=(type==1?4:16)) return false;
            } else if(!binding_type(type) || !cache_binding(p,pos+10,pos+10+rdlen,&names)) return false;
            has_requested_type=true;
        }
        uint32_t ttl=be32(p+pos+4);
        if(ttl>INT32_MAX) ttl=0;
        if(ttl<ttls->min_ttl) ttls->min_ttl=ttl;
        ttls->offset[i]=(uint16_t)(pos+4);
        pos+=10+rdlen;
    }
    return has_requested_type && cache_end(p,n,pos);
}
static void age_ttl(unsigned char *field,uint64_t age) {
    uint32_t ttl=be32(field);
    ttl=ttl<=INT32_MAX && ttl>age?ttl-(uint32_t)age:0;
    field[0]=(unsigned char)(ttl>>24);field[1]=(unsigned char)(ttl>>16);
    field[2]=(unsigned char)(ttl>>8);field[3]=(unsigned char)ttl;
}
static void age_forwarded_ttls(Query *q,const DnsInfo *info,uint64_t age) {
    if(!age || info->message_signature) return;
    unsigned char *p=q->response;
    size_t pos=info->question_end;
    size_t records=(size_t)be16(p+6)+be16(p+8)+be16(p+10);
    for(size_t i=0;i<records;i++) {
        /* Validation already checked each owner. Skip its wire form without
         * following pointers through TTL fields that may have been changed. */
        while(p[pos] && !(p[pos]&0xc0)) pos+=(size_t)p[pos]+1;
        pos+=(p[pos]&0xc0)?2:1;
        if(be16(p+pos)!=41) age_ttl(p+pos+4,age); /* OPT has flags here. */
        pos+=10+be16(p+pos+8);
    }
}
static uint64_t doh_response_age_ms(const CacheHeaders *headers,double transfer_seconds) {
    uint64_t age_ms=(uint64_t)headers->age*1000u+(uint64_t)(transfer_seconds*1000.0);
    if(headers->date_seen && headers->date!=(time_t)-1) {
        double apparent=difftime(time(NULL),headers->date);
        if(apparent>UINT32_MAX) apparent=UINT32_MAX;
        if(apparent>(double)age_ms/1000.0) age_ms=(uint64_t)apparent*1000u;
    }
    return age_ms;
}
static void cache_store(Query *q,const DnsInfo *info,uint64_t age_ms) {
    CacheTtls ttls;
    if(q->upstream!=&primary || !q->cache_key.len || !cache_ttls(q,info,&ttls)) return;
    if(ttls.negative) {
        unsigned char *field=q->response+ttls.offset[0];
        age_ttl(field,be32(field)-ttls.min_ttl);
    }
    const CacheHeaders *headers=&q->cache_headers;
    uint32_t limit=ttls.min_ttl<CACHE_MAX_TTL?ttls.min_ttl:CACHE_MAX_TTL;
    if(headers->max_age<limit) limit=headers->max_age;
    uint64_t lifetime=(uint64_t)limit*1000u;
    uint64_t now=dnsp_clock_ms(true);
    if(now && age_ms<lifetime) {
        CacheEntry *entry=cache_victim(&q->cache_key,now);
        if(!entry) return;
        /* Replacing an entry that could still be served for another question is an eviction;
         * refreshing the same question or reusing an expired slot is not. */
        if(cache_entry_retained(entry,now) && !cache_entry_matches(entry,&q->cache_key))
            metrics.cache_evictions[cache_qtype_index((uint16_t)((entry->key[1]<<8)|entry->key[2]))]++;
        entry->key_len=q->cache_key.len;
        entry->reply_len=q->resp_len;
        entry->ttls=ttls;
        entry->received_ms=entry->used_ms=now;
        entry->age_ms=age_ms;
        entry->expires_ms=now+lifetime-age_ms;
        memcpy(entry->key,q->cache_key.bytes,entry->key_len);
        memcpy(entry->reply,q->response,q->resp_len);
    }
}
static void set_ttl(unsigned char *field,uint32_t ttl) {
    field[0]=(unsigned char)(ttl>>24);field[1]=(unsigned char)(ttl>>16);
    field[2]=(unsigned char)(ttl>>8);field[3]=(unsigned char)ttl;
}
/* Answer from ENTRY.  A live entry has its TTLs aged.  An expired one (only
 * possible with --serve-stale) is a stale answer under RFC 8767: every TTL is
 * CACHE_STALE_TTL so resolvers ask again soon, and AD is never asserted. */
static bool cache_send(Query *q,const unsigned char *request,CacheEntry *entry,uint64_t now) {
    if(!entry || (!q->client && entry->reply_len>q->info.udp_limit) ||
       entry->reply_len<DNS_HEADER+q->info.qname_len+4) return false;
    entry->used_ms=now;
    unsigned char reply[CACHE_MAX_REPLY];
    memcpy(reply,entry->reply,entry->reply_len);
    memcpy(reply,request,2);
    /* The key ignores QNAME case. The stored question is uncompressed at the
     * same length, so restore this caller's spelling for 0x20 validation. */
    memcpy(reply+DNS_HEADER,request+DNS_HEADER,q->info.qname_len);
    if(cache_entry_live(entry,now)) {
        uint64_t age_ms=entry->age_ms+(now-entry->received_ms);
        for(size_t i=0;i<entry->ttls.count;i++) age_ttl(reply+entry->ttls.offset[i],age_ms/1000u);
    } else {
        for(size_t i=0;i<entry->ttls.count;i++) set_ttl(reply+entry->ttls.offset[i],CACHE_STALE_TTL);
        reply[3]&=(unsigned char)~0x20;
        metrics.cache_stale_served++;
    }
    reply_dns(q,reply,entry->reply_len,0,true);
    return true;
}
static bool cache_reply(Query *q,const unsigned char *request) {
    if(!q->cache_key.len) return false;
    uint64_t now=dnsp_clock_ms(true);
    return cache_send(q,request,cache_find(&q->cache_key,now),now);
}
/* The upstream failed for a query that has no fresh answer: serve an expired one if allowed. */
static bool cache_stale_reply(Query *q,const unsigned char *request,size_t request_len) {
    CacheKey key;
    if(!serve_stale_ms || !cache_key_for(request,request_len,&q->info,&key)) return false;
    uint64_t now=dnsp_clock_ms(true);
    return cache_send(q,request,cache_find_retained(&key,now),now);
}
static void record_client_query(Client *client) {
    if(client) {
        if(client->queries_started++>0) metrics.tcp_keepalive_queries++;
        metrics.tcp_queries++;
    } else metrics.udp_queries++;
}
enum { EDNS_PADDING_BLOCK=128, EDNS_PADDING_CODE=12 };
static size_t edns_padding_size(const unsigned char *p,size_t n,const DnsInfo *info) {
    if(!info->final_opt_rdlen || info->message_signature) return 0;
    for(size_t pos=info->final_opt_rdlen+2;pos<n;pos+=4+be16(p+pos+2)) {
        if(be16(p+pos)==EDNS_PADDING_CODE) return 0;
    }
    /* Include the option header in the padded DNS wire length. */
    size_t extra=4+(EDNS_PADDING_BLOCK-(n+4)%EDNS_PADDING_BLOCK)%EDNS_PADDING_BLOCK;
    return extra<=TCP_MAX-n?extra:0;
}
static void write_padded_query(unsigned char *out,const unsigned char *p,size_t n,
                               const DnsInfo *info,size_t extra) {
    memcpy(out,p,n);
    memset(out+n,0,extra);
    size_t rdlen=be16(p+info->final_opt_rdlen)+extra;
    out[info->final_opt_rdlen]=(unsigned char)(rdlen>>8);
    out[info->final_opt_rdlen+1]=(unsigned char)rdlen;
    out[n+1]=EDNS_PADDING_CODE;
    out[n+3]=(unsigned char)(extra-4);
}
/* A proxy-added request option is local to the upstream HTTPS exchange. */
static void strip_doh_padding(Query *q,const DnsInfo *info) {
    if(!q->added_padding || !info->final_opt_rdlen || info->message_signature) return;
    unsigned char *p=q->response;
    size_t start=info->final_opt_rdlen+2,write_pos=start;
    for(size_t pos=start;pos<q->resp_len;) {
        size_t len=4+be16(p+pos+2);
        if(be16(p+pos)!=EDNS_PADDING_CODE) {
            if(write_pos!=pos) memmove(p+write_pos,p+pos,len);
            write_pos+=len;
        }
        pos+=len;
    }
    size_t rdlen=write_pos-start;
    p[start-2]=(unsigned char)(rdlen>>8);
    p[start-1]=(unsigned char)rdlen;
    q->resp_len=write_pos;
}
/* A client's EDNS Client Subnet (RFC 7871) reveals its network prefix to the upstream
 * operator, and a DNS cookie (RFC 7873) is a stable identifier across queries. The
 * HTTPS exchange is authenticated by TLS, so neither helps the resolution. Remove them
 * in place from the final OPT record. A signed message (TSIG, SIG(0)) or an OPT that is
 * not the last record is forwarded unchanged, since rewriting it would break the
 * signature or the layout this parser verified. */
enum { EDNS_ECS_CODE=8, EDNS_COOKIE_CODE=10 };
static size_t strip_client_options(unsigned char *p,size_t n,const DnsInfo *info) {
    if(!info->final_opt_rdlen || info->message_signature) return n;
    size_t start=info->final_opt_rdlen+2,write_pos=start;
    uint64_t ecs=0,cookies=0;
    for(size_t pos=start;pos<n;) {
        size_t len=4+be16(p+pos+2);
        uint16_t code=be16(p+pos);
        bool drop=code==EDNS_COOKIE_CODE || (code==EDNS_ECS_CODE && !forward_ecs);
        if(drop) {
            if(code==EDNS_ECS_CODE) ecs++; else cookies++;
        } else {
            if(write_pos!=pos) memmove(p+write_pos,p+pos,len);
            write_pos+=len;
        }
        pos+=len;
    }
    if(write_pos==n) return n;
    size_t rdlen=write_pos-start;
    p[start-2]=(unsigned char)(rdlen>>8);
    p[start-1]=(unsigned char)rdlen;
    metrics.edns_ecs_stripped+=ecs;
    metrics.edns_cookies_stripped+=cookies;
    return write_pos;
}
static bool join_udp_query(const Query *pending,const unsigned char *data) {
    uint64_t arrival=clock_ms();
    UdpWaiter incoming={.peer=pending->peer,.peer_len=pending->peer_len,.local=pending->udp_local,.id=be16(data),
                        .deadline_ms=arrival+(uint64_t)doh_timeout_ms,.started_ms=arrival};
    Query *available=NULL;
    for(Query *q=active;q;q=q->next) {
        if(!q->shareable_udp || q->udp_fd!=pending->udp_fd || q->req_len!=pending->req_len ||
           memcmp(q->request+2,data+2,q->req_len-2)!=0) continue;
        if(incoming.id==be16(q->request) && dnsp_same_destination(incoming.local,q->udp_local) &&
           dnsp_same_peer(&incoming.peer,&q->peer)) return true;
        for(size_t i=0;i<q->udp_waiter_count;i++) {
            UdpWaiter *waiter=&q->udp_waiters[i];
            if(incoming.id==waiter->id && dnsp_same_destination(incoming.local,waiter->local) &&
               dnsp_same_peer(&incoming.peer,&waiter->peer)) return true;
        }
        if(!available && q->udp_waiter_count<MAX_UDP_WAITERS) available=q;
    }
    if(!available) return false;
    available->udp_waiters[available->udp_waiter_count++]=incoming;
    return true;
}
static bool submit_until(unsigned char *data,size_t len,Client *client,dnsp_socket_t udp_fd,
                         const struct sockaddr_storage *peer,dnsp_socklen_t peer_len,UdpLocal local,
                         uint64_t deadline_ms,Upstream *endpoint,uint64_t request_started_ms);
static void retry_udp_waiters(const Query *q,size_t count) {
    /* Coalescing accepts only plain, single-question cacheable queries. */
    unsigned char request[CACHE_MAX_QUERY];
    memcpy(request,q->request,q->req_len);
    for(size_t i=0;i<count;i++) {
        const UdpWaiter *waiter=&q->udp_waiters[i];
        struct sockaddr_storage peer={0};
        memcpy(&peer,&waiter->peer,sizeof(waiter->peer));
        request[0]=(unsigned char)(waiter->id>>8);
        request[1]=(unsigned char)waiter->id;
        (void)submit_until(request,q->req_len,NULL,q->udp_fd,&peer,waiter->peer_len,
                           waiter->local,waiter->deadline_ms,q->upstream,waiter->started_ms);
    }
}
static bool start_upstream(Query *q,long timeout_ms) {
    Upstream *endpoint=q->upstream;
    long version=endpoint->loopback_http?CURL_HTTP_VERSION_1_1:upstream_http_version;
    q->added_padding=q->padded_len && !endpoint->loopback_http;
    const unsigned char *post=(q->added_padding || (q->zero_upstream_id && !endpoint->loopback_http))
        ?q->request+q->req_len:q->request;
    size_t post_len=q->added_padding?q->padded_len:q->req_len;
    q->cache_headers=(CacheHeaders){.max_age=UINT32_MAX};
    q->attempt_started_ms=clock_ms();
    q->attempt_deadline_ms=q->attempt_started_ms+(uint64_t)timeout_ms;
    CURLcode setup_code=CURLE_OUT_OF_MEMORY;
    q->easy=acquire_easy();
    if(!q->easy) goto fail;
#define OPT(key,val) do {setup_code=curl_easy_setopt(q->easy,key,val);if(setup_code!=CURLE_OK) goto fail;}while(0)
    OPT(CURLOPT_URL,endpoint->url);
    if(endpoint->loopback_http || endpoint->bootstrap) OPT(CURLOPT_PROXY,"");
    if(endpoint->bootstrap) OPT(CURLOPT_RESOLVE,endpoint->bootstrap);
    OPT(CURLOPT_HTTPHEADER,doh_headers);
    OPT(CURLOPT_POSTFIELDS,post);
    OPT(CURLOPT_POSTFIELDSIZE_LARGE,(curl_off_t)post_len);
    OPT(CURLOPT_HTTP_VERSION,version);
    if(q->retried_stale) OPT(CURLOPT_FRESH_CONNECT,1L);
    if(version!=CURL_HTTP_VERSION_1_1) OPT(CURLOPT_PIPEWAIT,1L);
    OPT(CURLOPT_TCP_KEEPALIVE,1L);
    OPT(CURLOPT_WRITEFUNCTION,collect);
    OPT(CURLOPT_WRITEDATA,q);
    OPT(CURLOPT_HEADERFUNCTION,collect_doh_header);
    OPT(CURLOPT_HEADERDATA,q);
    OPT(CURLOPT_PRIVATE,q);
    OPT(CURLOPT_TIMEOUT_MS,timeout_ms);
    OPT(CURLOPT_CONNECTTIMEOUT_MS,doh_connect_ms);
    OPT(CURLOPT_SSL_VERIFYPEER,1L);
    OPT(CURLOPT_SSL_VERIFYHOST,2L);
    if(ca_file) OPT(CURLOPT_CAINFO,ca_file);
#ifdef _WIN32
    else {
        const char *bundled_ca=dnsp_bundled_ca();
        if(bundled_ca) OPT(CURLOPT_CAINFO,bundled_ca);
        OPT(CURLOPT_SSL_OPTIONS,(long)CURLSSLOPT_NATIVE_CA);
    }
#endif
    OPT(CURLOPT_FOLLOWLOCATION,0L);
    OPT(CURLOPT_NOSIGNAL,1L);
#undef OPT
    if(curl_multi_add_handle(multi,q->easy)!=CURLM_OK) {
        setup_code=CURLE_FAILED_INIT;
        goto fail;
    }
    q->next=active;active=q;active_count++;
    metrics.upstream_requests++;endpoint->requests++;
    return true;
fail:
    if(q->easy) curl_easy_cleanup(q->easy);
    q->easy=NULL;
    log_failure(LOG_SETUP,q->client!=NULL,setup_code,0,endpoint,0);
    return false;
}
static bool retryable_transport(CURLcode code) {
    switch(code) {
        case CURLE_COULDNT_RESOLVE_HOST:
        case CURLE_COULDNT_CONNECT:
        case CURLE_OPERATION_TIMEDOUT:
        case CURLE_GOT_NOTHING:
        case CURLE_SEND_ERROR:
        case CURLE_RECV_ERROR:
        case CURLE_PARTIAL_FILE:
        case CURLE_HTTP2_STREAM:
#if LIBCURL_VERSION_NUM >= 0x074400 /* 7.68.0 */
        case CURLE_HTTP3:
#endif
            return true;
        default:
            return false;
    }
}
static bool h3_verification_pending(CURL *easy,CURLcode code) {
#if LIBCURL_VERSION_NUM >= 0x074200
    if(upstream_http_version!=CURL_HTTP_VERSION_3 ||
       (code!=CURLE_COULDNT_CONNECT && code!=CURLE_OPERATION_TIMEDOUT && code!=CURLE_RECV_ERROR)) return false;
    const curl_version_info_data *info=curl_version_info(CURLVERSION_NOW);
    if(!info || !info->ssl_version || strncmp(info->ssl_version,"OpenSSL/",sizeof("OpenSSL/")-1)) return false;
    /* libcurl's OpenSSL backend initializes the verify result to 1. QUIC can
     * do this before either transport connects. Check both timings since
     * libcurl may race QUIC with a TCP/TLS attempt to the same origin.
     * Winsock can report an ICMP port refusal as CURLE_RECV_ERROR. */
    curl_off_t connected=0,handshake=0;
    return curl_easy_getinfo(easy,CURLINFO_CONNECT_TIME_T,&connected)==CURLE_OK && !connected &&
           curl_easy_getinfo(easy,CURLINFO_APPCONNECT_TIME_T,&handshake)==CURLE_OK && !handshake;
#else
    (void)easy;(void)code;
    return false;
#endif
}
/* Replay only a standard IN question with no server-specific options or keys. */
static bool failover_eligible(const unsigned char *data,const DnsInfo *info) {
    if(be16(data+4)!=1 || info->qclass!=1 || info->qtype==249 || info->qtype==250) return false;
    unsigned additional=be16(data+10);
    return !additional || (additional==1 && info->final_opt_rdlen && !be16(data+info->final_opt_rdlen));
}
static size_t parallel_backups(void) {
    size_t count=0;
    for(Query *q=active;q;q=q->next) if(q->hedge_secondary && q->hedge_peer) count++;
    return count;
}
static void move_query_owner(Query *to,const Query *from) {
    to->client=from->client;to->generation=from->generation;
    to->peer=from->peer;to->peer_len=from->peer_len;to->udp_fd=from->udp_fd;
    to->udp_local=from->udp_local;to->started_ms=from->started_ms;
    to->udp_waiter_count=from->udp_waiter_count;
    memcpy(to->udp_waiters,from->udp_waiters,sizeof(to->udp_waiters));
    to->hedge_secondary=false;
}
static void finish_hedge(Query *q,bool validated) {
    Query *peer=q->hedge_peer;
    if(peer) {
        if(q->hedge_secondary) move_query_owner(q,peer);
        q->hedge_peer=NULL;peer->hedge_peer=NULL;
        metrics.hedges_cancelled++;
        remove_query(peer);
    }
    q->hedge_secondary=false;q->hedge_at_ms=0;
    if(validated && q->hedge_launched) {
        if(q->upstream==&primary) metrics.hedge_primary_wins++;
        else metrics.hedge_backup_wins++;
    }
}
static void hedge_tick(uint64_t now) {
    if(!upstream_hedge_ms) return;
    for(Query *q=active;q;q=q->next) {
        if(!q->hedge_at_ms || now<q->hedge_at_ms) continue;
        q->hedge_at_ms=0; /* Capacity pressure must not create a busy poll loop. */
        if(policy_query_blocked(&q->info) || now>=q->failover_deadline_ms) continue;
        if(!q->upstream->loopback_http) {
            curl_off_t ready=0;
            long verify=1,proxy_verify=1;
            /* Keep certificate and CONNECT rejections fail-closed. Until the
             * primary authenticates, preserve the configured sequential budget.
             * PRETRANSFER also covers an already authenticated reused TLS
             * connection, whose APPCONNECT timestamp is zero. */
            if(curl_easy_getinfo(q->easy,CURLINFO_PRETRANSFER_TIME_T,&ready)!=CURLE_OK || !ready ||
               curl_easy_getinfo(q->easy,CURLINFO_SSL_VERIFYRESULT,&verify)!=CURLE_OK || verify ||
               curl_easy_getinfo(q->easy,CURLINFO_PROXY_SSL_VERIFYRESULT,&proxy_verify)!=CURLE_OK || proxy_verify) {
                q->hedge_at_ms=now+10;continue;
            }
            if(curl_easy_setopt(q->easy,CURLOPT_TIMEOUT_MS,
                    (long)(q->failover_deadline_ms-q->attempt_started_ms))!=CURLE_OK) {
                metrics.hedges_suppressed++;continue;
            }
            q->attempt_deadline_ms=q->failover_deadline_ms;
        }
        if(active_count>=MAX_ACTIVE || parallel_backups()>=MAX_PARALLEL_BACKUPS) {
            metrics.hedges_suppressed++;continue;
        }
        Query *other=malloc(sizeof(*other));
        if(!other) {metrics.hedges_suppressed++;continue;}
        *other=*q;
        other->request=NULL;other->response=NULL;other->easy=NULL;
        other->resp_len=other->resp_cap=0;other->cache_key.len=0;
        other->upstream=&backup;other->shareable_udp=false;other->udp_waiter_count=0;
        other->hedge_peer=NULL;other->hedge_secondary=true;other->retried_stale=false;
        size_t bytes=q->req_len+q->wire_copy_len;
        other->request=malloc(bytes);
        if(!other->request) {free(other);metrics.hedges_suppressed++;continue;}
        memcpy(other->request,q->request,bytes);
        now=clock_ms();
        if(now>=q->failover_deadline_ms) {free_query(other);continue;}
        if(!start_upstream(other,(long)(q->failover_deadline_ms-now))) {
            free_query(other);metrics.hedges_suppressed++;continue;
        }
        q->hedge_launched=other->hedge_launched=true;
        q->hedge_peer=other;other->hedge_peer=q;
        metrics.hedges_started++;
    }
}
static bool primary_security_failure(Query *q,CURLcode code,long status,long proxy_status) {
    if(q->upstream!=&primary) return false;
    long verify=0,proxy_verify=0;
    curl_easy_getinfo(q->easy,CURLINFO_SSL_VERIFYRESULT,&verify);
    curl_easy_getinfo(q->easy,CURLINFO_PROXY_SSL_VERIFYRESULT,&proxy_verify);
    return proxy_status>=300 || proxy_verify ||
        (verify && (verify!=1 || status || proxy_status || !h3_verification_pending(q->easy,code))) ||
        code==CURLE_PEER_FAILED_VERIFICATION || code==CURLE_SSL_CACERT_BADFILE ||
        code==CURLE_SSL_CONNECT_ERROR;
}
static bool retry_stale_connection(Query *q,CURLcode code,long status,long proxy_status,long connects) {
    if(q->retried_stale || connects || status || q->resp_len ||
       (code!=CURLE_SEND_ERROR && code!=CURLE_RECV_ERROR && code!=CURLE_GOT_NOTHING && code!=CURLE_HTTP2) ||
       !failover_eligible(q->request,&q->info)) return false;
    long verify=0,proxy_verify=0;
    if(curl_easy_getinfo(q->easy,CURLINFO_SSL_VERIFYRESULT,&verify)!=CURLE_OK || verify ||
       curl_easy_getinfo(q->easy,CURLINFO_PROXY_SSL_VERIFYRESULT,&proxy_verify)!=CURLE_OK ||
       proxy_verify || proxy_status>=300) return false;
    uint64_t now=clock_ms();
    if(now>=q->attempt_deadline_ms) return false;
    uint64_t deadline=q->attempt_deadline_ms;
    q->retried_stale=true;
    detach_query(q);
    now=clock_ms();
    if(now>=deadline) return false;
    /* A plain DNS lookup can be replayed once when a pooled connection dies
     * before a response. Keep the original attempt budget and force a fresh
     * connection, including when an idle TLS closure surfaces as a framing
     * error before libcurl can detect that the pooled connection is dead. */
    bool started=start_upstream(q,(long)(deadline-now));
    q->attempt_deadline_ms=deadline;
    return started;
}
static bool retry_on_backup(Query *q,CURLcode code,long status,long proxy_status) {
    if(q->upstream!=&primary || !q->failover_deadline_ms || status>=300 || !retryable_transport(code))
        return false;
    /* A CONNECT denial or TLS error can also surface as a transport failure. */
    long verify=0,proxy_verify=0;
    curl_easy_getinfo(q->easy,CURLINFO_SSL_VERIFYRESULT,&verify);
    curl_easy_getinfo(q->easy,CURLINFO_PROXY_SSL_VERIFYRESULT,&proxy_verify);
    if(proxy_status>=300 || proxy_verify) return false;
    if(verify && (verify!=1 || status || proxy_status || !h3_verification_pending(q->easy,code))) return false;
    uint64_t now=clock_ms();
    if(now>=q->failover_deadline_ms) return false;

    detach_query(q);
    free(q->response);
    q->response=NULL;q->resp_len=q->resp_cap=0;
    q->upstream=&backup;
    q->hedge_at_ms=0;
    q->cache_key.len=0;
    q->shareable_udp=false; /* Keep the existing waiters on this query. */
    now=clock_ms();
    if(now>=q->failover_deadline_ms) return false;
    if(!start_upstream(q,(long)(q->failover_deadline_ms-now))) return false;
    metrics.failovers[failover_reason(code)]++;
    return true;
}
static void record_phase(TimingPhase phase,curl_off_t usec) {
    observe_latency(&metrics.upstream_phase[phase],(double)usec/1e6);
}
static void record_upstream_phases(CURL *easy,long connects) {
    curl_off_t ready=0,first_byte=0;
#if LIBCURL_VERSION_NUM >= 0x080600
    curl_off_t queue=0;
    if(curl_easy_getinfo(easy,CURLINFO_QUEUE_TIME_T,&queue)==CURLE_OK && queue>=0)
        record_phase(PHASE_QUEUE,queue);
#endif
    if(connects>0) {
        curl_off_t connected=0,handshake=0;
        if(curl_easy_getinfo(easy,CURLINFO_CONNECT_TIME_T,&connected)==CURLE_OK &&
           curl_easy_getinfo(easy,CURLINFO_APPCONNECT_TIME_T,&handshake)==CURLE_OK &&
           connected>0 && handshake>=connected)
            record_phase(PHASE_TLS,handshake-connected);
    }
    if(curl_easy_getinfo(easy,CURLINFO_PRETRANSFER_TIME_T,&ready)==CURLE_OK &&
       curl_easy_getinfo(easy,CURLINFO_STARTTRANSFER_TIME_T,&first_byte)==CURLE_OK &&
       ready>0 && first_byte>=ready)
        record_phase(PHASE_FIRST_BYTE,first_byte-ready);
}
static void complete(Query *q,CURLcode code,bool deadline_expired) {
    long status=0,version=0,connects=0;
    uint64_t enqueued_before=q->client?q->client->out_enqueued:0;
    char *content_type=NULL;
    double seconds=0;
    curl_easy_getinfo(q->easy,CURLINFO_RESPONSE_CODE,&status);
    curl_easy_getinfo(q->easy,CURLINFO_HTTP_VERSION,&version);
    curl_easy_getinfo(q->easy,CURLINFO_NUM_CONNECTS,&connects);
    curl_easy_getinfo(q->easy,CURLINFO_TOTAL_TIME,&seconds);
    if(deadline_expired) seconds=(double)(clock_ms()-q->attempt_started_ms)/1000.0;
    curl_easy_getinfo(q->easy,CURLINFO_CONTENT_TYPE,&content_type);
    record_upstream_phases(q->easy,connects);
    observe_latency(&metrics.upstream_latency,seconds);
    if(connects>0) metrics.requests_new_connections+=(uint64_t)connects;
    else if(code==CURLE_OK) metrics.requests_reused_connections++;
    if(version==CURL_HTTP_VERSION_1_0 || version==CURL_HTTP_VERSION_1_1) metrics.http1++;
    else if(version==CURL_HTTP_VERSION_2_0) metrics.http2++;
#if LIBCURL_VERSION_NUM >= 0x074200 /* 7.66.0 */
    else if(version==CURL_HTTP_VERSION_3) metrics.http3++;
#endif
    DnsInfo response;
    bool success_status=status>=200 && status<300;
    Failure failure=LOG_COUNT;
    if(code==CURLE_OPERATION_TIMEDOUT) failure=LOG_TIMEOUT;
    else if(code!=CURLE_OK) failure=LOG_TRANSPORT;
    else if(!success_status) failure=LOG_STATUS;
    else if(!dns_content_type(content_type)) failure=LOG_CONTENT;
    else if(q->resp_len<DNS_HEADER ||
            be16(q->response)!=(q->zero_upstream_id && !q->upstream->loopback_http?0:q->client_id) ||
            dns_parse(q->response,q->resp_len,&q->info,&response)!=DNS_OK ||
            (q->zero_upstream_id && !q->upstream->loopback_http && response.message_signature)) failure=LOG_DNS;
    bool denied_name=policy_query_blocked(&q->info);
    int filtered=denied_name?1:0;
    if(!filtered && failure==LOG_COUNT) {
        filtered=policy_aliases(q->response,q->resp_len,&q->info,&response);
        if(filtered<0) failure=LOG_DNS;
    }
    size_t retries=0;
    if(filtered>0) {
        finish_hedge(q,failure==LOG_COUNT);
        if(failure==LOG_COUNT) {metrics.upstream_ok++;q->upstream->replies++;}
        else {
            metrics.upstream_failed++;q->upstream->failures++;
            if(failure==LOG_TIMEOUT) metrics.upstream_timeouts++;
        }
        send_policy_block(q,q->request,!denied_name);
    } else if(failure==LOG_COUNT) {
        finish_hedge(q,true);
        strip_doh_padding(q,&response);
        if(q->zero_upstream_id && !q->upstream->loopback_http) {
            q->response[0]=(unsigned char)(q->client_id>>8);
            q->response[1]=(unsigned char)q->client_id;
        }
        metrics.upstream_ok++;q->upstream->replies++;
        uint64_t age_ms=doh_response_age_ms(&q->cache_headers,seconds);
        bool reusable=status==200 && !q->cache_headers.blocked && !response.message_signature &&
                      age_ms<(uint64_t)q->cache_headers.max_age*1000u;
        if(reusable) cache_store(q,&response,age_ms);
        else {retries=q->udp_waiter_count;q->udp_waiter_count=0;}
        age_forwarded_ttls(q,&response,age_ms/1000u);
        if(!q->client && q->resp_len>q->info.udp_limit) send_truncated(q,&response);
        else {
            unsigned rcode=q->response[3]&0x0f;
            bool satisfies_query=!(q->response[2]&0x02) && !response.opt_ext_rcode &&
                                 (rcode==0 || rcode==3); /* Complete NOERROR or NXDOMAIN. */
            reply_dns(q,q->response,q->resp_len,response.opt_ext_rcode,satisfies_query);
        }
    } else {
        metrics.upstream_failed++;q->upstream->failures++;
        if(failure==LOG_TIMEOUT) metrics.upstream_timeouts++;
        if(failure==LOG_CONTENT || failure==LOG_DNS) metrics.invalid_responses++;
        long proxy_status=0;
        curl_easy_getinfo(q->easy,CURLINFO_HTTP_CONNECTCODE,&proxy_status);
        log_failure(failure,q->client!=NULL,code,status,q->upstream,proxy_status);
        if(q->hedge_peer) {
            if(!primary_security_failure(q,code,status,proxy_status)) {
                if(!q->hedge_secondary) move_query_owner(q->hedge_peer,q);
                detach_query(q);free_query(q);return; /* The other attempt still owns the reply. */
            }
            finish_hedge(q,false); /* A primary TLS/proxy rejection remains fail-closed. */
        }
        if(!q->hedge_launched && retry_stale_connection(q,code,status,proxy_status,connects)) return;
        if(!q->hedge_launched && retry_on_backup(q,code,status,proxy_status)) return;
        if(!cache_stale_reply(q,q->request,q->req_len)) send_error(q,q->request,2);
    }
    Client *client=q->client;
    bool attached=client && client->fd!=DNSP_BAD_SOCKET && client->generation==q->generation;
    if(attached) tcp_untrack(client,q->client_id);
    detach_query(q);
    /* Completing without queuing any reply leaves the client waiting forever. */
    if(attached && client->out_enqueued==enqueued_before) close_client(client);
    if(retries) retry_udp_waiters(q,retries);
    free_query(q);
}
/* Request slots held by one source, parallel backup attempts included. */
static size_t source_inflight(const struct sockaddr_storage *source) {
    size_t count=0;
    for(const Query *q=active;q;q=q->next)
        if(dnsp_same_tcp_source(&q->source,source)) count++;
    return count;
}
static bool submit_until(unsigned char *data,size_t len,Client *client,dnsp_socket_t udp_fd,
                         const struct sockaddr_storage *peer,dnsp_socklen_t peer_len,UdpLocal local,
                         uint64_t deadline_ms,Upstream *endpoint,uint64_t request_started_ms) {
    DnsInfo info;
    DnsResult result=dns_parse(data,len,NULL,&info);
    if(result==DNS_OK) {
        size_t stripped=strip_client_options(data,len,&info);
        if(stripped!=len) {len=stripped;result=dns_parse(data,len,NULL,&info);}
    }
    if(result==DNS_DROP) {metrics.invalid_queries++;return false;}
    Query pending={.req_len=len,.info=info,.client=client,.generation=client?client->generation:0,
                   .client_id=be16(data),
                   .udp_fd=udp_fd,.peer_len=peer_len,.udp_local=local,.upstream=endpoint,
                   .started_ms=request_started_ms?request_started_ms:client?client->query_started_ms:clock_ms()};
    if(peer) pending.peer=*peer;
    pending.source=client?client->source:pending.peer;
    if(result!=DNS_OK) {
        if(result==DNS_FORMERR) metrics.invalid_queries++;
        send_error(&pending,data,result==DNS_NOTIMP?4:1);
        return true;
    }
    if(policy_query_blocked(&info)) {
        record_client_query(client);
        send_policy_block(&pending,data,false);
        return true;
    }
    long timeout_ms=doh_timeout_ms;
    if(deadline_ms) {
        uint64_t now=clock_ms();
        if(now>=deadline_ms) {
            if(!cache_stale_reply(&pending,data,len)) send_error(&pending,data,2);
            return true;
        }
        if(deadline_ms-now<(uint64_t)timeout_ms) timeout_ms=(long)(deadline_ms-now);
    } else if(endpoint==&primary) (void)cache_key_for(data,len,&info,&pending.cache_key);
    if(pending.cache_key.len) {
        if(cache_reply(&pending,data)) {
            metrics.cache_hits++;
            metrics.cache_lookups[cache_qtype_index(info.qtype)][1]++;
            record_client_query(client);
            return true;
        }
        metrics.cache_misses++;
        metrics.cache_lookups[cache_qtype_index(info.qtype)][0]++;
    }
    /* Share only unsigned UDP cacheable types without additional records. */
    pending.shareable_udp=!deadline_ms && !client &&
                          ((pending.peer.ss_family==AF_INET && peer_len==sizeof(struct sockaddr_in)) ||
                           (pending.peer.ss_family==AF_INET6 && peer_len==sizeof(struct sockaddr_in6))) &&
                          !be16(data+10) && (address_type(info.qtype) || binding_type(info.qtype)) &&
                          plain_query(data,&info);
    if(pending.shareable_udp && join_udp_query(&pending,data)) {
        metrics.udp_queries_coalesced++;
        record_client_query(NULL);
        return true;
    }
    /* A full pool is overload whoever asks; the per-source share only limits a source
     * while other sources could still be served. */
    if(active_count>=MAX_ACTIVE) {
        log_failure(LOG_CAPACITY,client!=NULL,CURLE_OK,0,NULL,0);
        goto reject;
    }
    /* Retries of an admitted query (deadline_ms set) keep their slot. */
    if(!deadline_ms && source_inflight(&pending.source)>=source_inflight_limit) {
        metrics.source_limited[client!=NULL]++;
        log_failure(LOG_SOURCE,client!=NULL,CURLE_OK,0,NULL,0);
        send_error(&pending,data,2);
        return true; /* A local reply is queued for a valid TCP query. */
    }

    if(endpoint==&primary && backup.url && failover_eligible(data,&info) && timeout_ms>1) {
        pending.failover_deadline_ms=deadline_ms?deadline_ms:clock_ms()+(uint64_t)timeout_ms;
        if(upstream_hedge_ms) pending.hedge_at_ms=clock_ms()+(uint64_t)upstream_hedge_ms;
        if(!upstream_hedge_ms || !endpoint->loopback_http) {
            /* The configured DoH deadline is bounded to 60,000 ms. Round down
             * but keep both attempts eligible for at least a millisecond. */
            timeout_ms=timeout_ms*failover_primary_share/100;
            if(!timeout_ms) timeout_ms=1;
        }
    }
    Query *q=malloc(sizeof(*q));
    if(!q) goto setup_failure;
    *q=pending;
    bool https=!endpoint->loopback_http || (q->failover_deadline_ms && !backup.loopback_http);
    size_t extra=edns_padding && https?edns_padding_size(data,len,&info):0;
    q->zero_upstream_id=doh_zero_id && https && !info.message_signature && failover_eligible(data,&info);
    q->wire_copy_len=extra || q->zero_upstream_id ? len+extra : 0;
    q->request=malloc(len+q->wire_copy_len);
    if(!q->request) {free(q);goto setup_failure;}
    memcpy(q->request,data,len);
    if(extra) {
        /* Keep the original wire key and question for cache and reply handling. */
        write_padded_query(q->request+len,data,len,&info,extra);
        q->padded_len=len+extra;
    } else if(q->zero_upstream_id) memcpy(q->request+len,data,len);
    if(q->zero_upstream_id) {
        q->request[len]=0;
        q->request[len+1]=0;
    }
    if(!start_upstream(q,timeout_ms)) {free_query(q);goto reject;}
    if(client) tcp_track(client,q->client_id);
    if(!deadline_ms) record_client_query(client);
    return true;
setup_failure:
    log_failure(LOG_SETUP,client!=NULL,CURLE_OUT_OF_MEMORY,0,endpoint,0);
reject:
    metrics.overload++;
    send_error(&pending,data,2);
    return true; /* A local reply is queued for a valid TCP query. */
}
static bool submit(unsigned char *data,size_t len,Client *client,dnsp_socket_t udp_fd,
                   const struct sockaddr_storage *peer,dnsp_socklen_t peer_len,UdpLocal local) {
    return submit_until(data,len,client,udp_fd,peer,peer_len,local,0,&primary,0);
}
#ifdef __APPLE__
#include <launch.h>
/* launchd binds privileged sockets; the resolver itself runs as nobody. */
static dnsp_socket_t launchd_listener(int type,const char *ip,int port) {
    bool ipv6=!strcmp(ip,"::1");
    if(port!=53 || (!ipv6 && strcmp(ip,"127.0.0.1"))) return DNSP_BAD_SOCKET;
    const char *name=type==SOCK_DGRAM?(ipv6?"UDP6":"UDP4"):(ipv6?"TCP6":"TCP4");
    int *fds=NULL;size_t count=0;
    int error=launch_activate_socket(name,&fds,&count);
    int fd=-1;
    if(!error && count==1) {
        errno=0;
        struct sockaddr_storage addr={0};socklen_t len=sizeof(addr),size=sizeof(int);
        int actual=0;
        bool ok=getsockname(fds[0],(struct sockaddr*)&addr,&len)==0 &&
            getsockopt(fds[0],SOL_SOCKET,SO_TYPE,&actual,&size)==0 && actual==type;
        if(ipv6) ok=ok && addr.ss_family==AF_INET6 &&
            ((struct sockaddr_in6*)&addr)->sin6_port==htons(53) &&
            IN6_IS_ADDR_LOOPBACK(&((struct sockaddr_in6*)&addr)->sin6_addr);
        else ok=ok && addr.ss_family==AF_INET &&
            ((struct sockaddr_in*)&addr)->sin_port==htons(53) &&
            ((struct sockaddr_in*)&addr)->sin_addr.s_addr==htonl(INADDR_LOOPBACK);
        /* Darwin defines SO_ACCEPTCONN but does not expose it via getsockopt.
         * Re-listening on the validated bound socket is supported and ensures
         * the same backlog as a foreground listener without rebinding port 53. */
        if(type==SOCK_STREAM) ok=ok && listen(fds[0],128)==0;
        if(ok && nonblock(fds[0])==0 && dnsp_listener_options(fds[0]) &&
           (type!=SOCK_DGRAM || dnsp_udp_prepare(fds[0],addr.ss_family,false))) {fd=fds[0];fds[0]=-1;}
        if(fd<0) error=errno?errno:EINVAL;
    } else if(!error) error=EINVAL;
    for(size_t i=0;i<count;i++) if(fds[i]>=0) close(fds[i]);
    free(fds);
    if(fd<0) fprintf(stderr,"level=error event=launchd_socket name=%s error=%d\n",name,error);
    return fd;
}
#endif
static dnsp_socket_t listener(const char *role,int type,const char *bindip,int port) {
#ifdef __APPLE__
    if(getenv("DNSP_LAUNCHD") && !strcmp(getenv("DNSP_LAUNCHD"),"1") && strcmp(role,"metrics"))
        return launchd_listener(type,bindip,port);
#endif
    char service[16];
    snprintf(service,sizeof(service),"%d",port);
    struct addrinfo hints={.ai_family=AF_UNSPEC,.ai_socktype=type,.ai_flags=AI_NUMERICHOST|AI_NUMERICSERV};
    struct addrinfo *address=NULL;
    if(getaddrinfo(bindip,service,&hints,&address)!=0 || !address) {
        fprintf(stderr,"level=error event=listener_address role=%s port=%d\n",role,port);
        return DNSP_BAD_SOCKET;
    }
    int family=address->ai_family;
    bool wildcard=family==AF_INET ? ((struct sockaddr_in*)address->ai_addr)->sin_addr.s_addr==htonl(INADDR_ANY)
        : IN6_IS_ADDR_UNSPECIFIED(&((struct sockaddr_in6*)address->ai_addr)->sin6_addr);
    bool local=family==AF_INET
        ? (ntohl(((struct sockaddr_in*)address->ai_addr)->sin_addr.s_addr)>>24)==127
        : IN6_IS_ADDR_LOOPBACK(&((struct sockaddr_in6*)address->ai_addr)->sin6_addr);
    dnsp_socket_t fd=socket(family,type,0);
    if(fd!=DNSP_BAD_SOCKET) {
        int only=1;
        bool options=dnsp_listener_options(fd) &&
                     (family!=AF_INET6 || setsockopt(fd,IPPROTO_IPV6,IPV6_V6ONLY,(const char*)&only,sizeof(only))==0) &&
                     (type!=SOCK_DGRAM || dnsp_udp_prepare(fd,family,wildcard));
        if(options && nonblock(fd)==0 && bind(fd,address->ai_addr,(dnsp_socklen_t)address->ai_addrlen)==0 &&
           (type!=SOCK_STREAM || listen(fd,128)==0)) {
            if(!local && !strcmp(role,"dns_udp"))
                fprintf(stderr,"level=warning event=dns_exposure address=%s port=%d action=restrict_clients_in_firewall"
                        " allow_clients=%zu\n",bindip,port,allow_net_count);
            freeaddrinfo(address);return fd;
        }
    }
    int error=dnsp_socket_error();
    freeaddrinfo(address);
    if(fd!=DNSP_BAD_SOCKET) dnsp_close(fd);
    fprintf(stderr,"level=error event=listener_failed role=%s port=%d errno=%d message=%s\n",
            role,port,error,dnsp_socket_message(error));
    return DNSP_BAD_SOCKET;
}
/* A connection keeps up to TCP_MAX_PIPELINE queries outstanding: dispatched
 * upstream, or answered with the reply not yet written. Replies are written as
 * they complete, so they may be out of request order (RFC 7766 section 6.2.1.1);
 * clients match them by ID. Framing reads stop exactly at a message boundary
 * and one complete frame may wait for capacity. Further pipelined messages stay
 * in the kernel receive buffer (backpressure). A frame whose ID is already
 * outstanding waits for that reply to be written, which keeps clients that
 * reuse an ID in request order. */
static bool start_tcp_query(Client *c) {
    if(c->fd==DNSP_BAD_SOCKET || !c->need || c->have!=c->need) return true;
    if(c->inflight+c->out_count>=TCP_MAX_PIPELINE || tcp_id_outstanding(c,be16(c->in))) return true;
    if(c->inflight && active_count>=TCP_PARALLEL_ACTIVE_LIMIT) return true;
    unsigned inflight_before=c->inflight;
    uint64_t enqueued_before=c->out_enqueued;
    /* Accepted work either starts an upstream query or queues a local reply. */
    if(!submit(c->in,c->need,c,-1,NULL,0,(UdpLocal){0}) ||
       (c->inflight==inflight_before && c->out_enqueued==enqueued_before)) {
        close_client(c);
        return false;
    }
    free(c->in);c->in=NULL;
    c->have=c->need=0; /* submit() owns a copy of the complete wire request */
    c->query_started_ms=0;
    return true;
}
static short tcp_events(const Client *c) {
    short ev=0;
    if(c->out_head) ev|=POLLOUT;
    /* No POLLIN when a complete successor frame is buffered: avoid spin. */
    if(!c->read_eof && (!c->need || c->have<c->need)) ev|=POLLIN;
    return ev;
}
static void tcp_io(Client *c,short events) {
    if(c->fd==DNSP_BAD_SOCKET) return;
    while(c->out_head && (events&POLLOUT)) {
        OutFrame *frame=c->out_head;
        dnsp_ssize_t n=dnsp_send(c->fd,frame->data+c->sent,frame->len-c->sent);
        if(n>0) c->sent+=(size_t)n;
        else if(n<0 && dnsp_socket_retry()) break;
        else {close_client(c);return;}
        if(c->sent<frame->len) break;
        record_client_reply(frame->started_ms,true,frame->satisfies_query,frame->rcode);
        c->out_head=frame->next;
        if(!c->out_head) c->out_tail=NULL;
        free(frame);
        c->out_count--;c->sent=0;
        c->write_deadline=c->out_head?clock_ms()+tcp_io_ms:0;
        c->idle_since_ms=clock_ms();
        if(c->need && c->have==c->need && !start_tcp_query(c)) return;
        if(c->read_eof && !c->inflight && !c->out_head) {close_client(c);return;}
    }
    if(c->fd==DNSP_BAD_SOCKET || c->read_eof ||
       (c->need && c->have==c->need) || !(events&POLLIN)) return;
    unsigned char *frame=c->need?c->in:c->length;
    size_t target=c->need?c->need:sizeof(c->length);
    dnsp_ssize_t n=dnsp_recv(c->fd,frame+c->have,target-c->have);
    if(n==0) {
        c->read_eof=true;
        metrics.tcp_half_closes++;
        /* A half-closed writer may still be waiting to read its replies. */
        if(c->have || c->need) {close_client(c);return;}
        if(!c->inflight && !c->out_head) close_client(c);
        return;
    }
    if(n<0) {if(!dnsp_socket_retry()) close_client(c);return;}
    if(!c->have && !c->need) c->frame_deadline=clock_ms()+tcp_io_ms;
    c->have+=(size_t)n;
    if(!c->need && c->have==sizeof(c->length)) {
        size_t length=be16(c->length);
        if(length<DNS_HEADER) {close_client(c);return;}
        c->in=malloc(length);
        if(!c->in) {
            log_failure(LOG_TCP_BUFFER,true,CURLE_OUT_OF_MEMORY,0,NULL,0);
            close_client(c);
            return;
        }
        c->need=length;c->have=0;
    }
    if(c->need && c->have==c->need) {
        c->frame_deadline=0;
        c->query_started_ms=clock_ms();
        if(start_tcp_query(c) && c->need && c->have==c->need) metrics.tcp_pipeline_buffered++;
    }
}
static void udp_io(dnsp_socket_t fd) {
    static unsigned char buf[UDP_RX_MAX]; /* maximum IPv4 UDP payload */
    size_t received=0;
    for(int i=0;i<UDP_BATCH_PACKETS && received<UDP_BATCH_BYTES;i++) {
        struct sockaddr_storage peer={0};
        dnsp_socklen_t peer_len=sizeof(peer);
        UdpLocal local={0};
        bool truncated=false;
        dnsp_ssize_t n=dnsp_recv_udp(fd,buf,sizeof(buf),&peer,&peer_len,&local,&truncated);
        if(n<0) break;
        received+=(size_t)n;
        if(!client_allowed(&peer)) {metrics.client_denied[0]++;continue;} /* silent: no reply to scanners or spoofed sources */
        if(truncated) {metrics.invalid_queries++;continue;}
        (void)submit(buf,(size_t)n,NULL,fd,&peer,peer_len,local);
    }
}
static void drain_completions(void) {
    int remaining;CURLMsg *msg;
    while((msg=curl_multi_info_read(multi,&remaining))) {
        if(msg->msg==CURLMSG_DONE) {
            Query *q=NULL;
            curl_easy_getinfo(msg->easy_handle,CURLINFO_PRIVATE,&q);
            if(q) complete(q,msg->data.result,false);
        }
    }
}
static void expire_hedged_queries(uint64_t now) {
    if(!upstream_hedge_ms) return;
    for(;;) {
        Query *expired=NULL;
        for(Query *q=active;q;q=q->next)
            if(q->failover_deadline_ms && now>=q->failover_deadline_ms) {expired=q;break;}
        if(!expired) return;
        /* A mid-transfer CURLOPT_TIMEOUT_MS extension does not necessarily
         * rearm libcurl's original expiry timer. Enforce the logical deadline
         * independently, including capacity-suppressed races. */
        finish_hedge(expired,false);
        complete(expired,CURLE_OPERATION_TIMEDOUT,true);
    }
}
static bool drive_curl(curl_socket_t fd,int events) {
    int running;
    CURLMcode code=curl_multi_socket_action(multi,fd,events,&running);
    if(code!=CURLM_OK) {
        fprintf(stderr,"level=error event=curl_multi_action code=%d message=%s\n",
                (int)code,curl_multi_strerror(code));
        return false;
    }
    drain_completions();
    return true;
}
static void close_metric(MetricClient *c) {
    if(c->fd!=DNSP_BAD_SOCKET) dnsp_close(c->fd);
    c->fd=DNSP_BAD_SOCKET;c->have=c->reply_len=c->sent=0;c->generation++;
}
static size_t tcp_open_count(void) {
    size_t n=0;for(size_t i=0;i<MAX_CLIENTS;i++) if(clients[i].fd!=DNSP_BAD_SOCKET) n++;
    return n;
}
static size_t cache_live_count(uint64_t now) {
    /* The cache leaves expired bytes in place. Count only entries that could
     * still be replayed; sampling never mutates or refreshes them. */
    size_t live=0;
    for(size_t i=0;answer_cache && i<cache_entries;i++) {
        if(cache_entry_live(&answer_cache[i],now)) live++;
    }
    return live;
}
static void report_status(uint64_t uptime_ms,const char *bindip,int port,int metrics_port,
                          const char *http_preference,int max_host_connections) {
    fprintf(stderr,"level=info event=stats uptime_ms=%" PRIu64
            " address=%s port=%d metrics_port=%d upstream_scheme=%s http_preference=%s bootstrap=%s backup=%s"
            " max_host_connections=%d doh_connect_ms=%ld doh_timeout_ms=%ld failover_primary_share=%ld"
            " tcp_idle_ms=%" PRIu64 " tcp_io_ms=%" PRIu64
            " queries_satisfied=%" PRIu64 " udp_queries=%" PRIu64 " tcp_queries=%" PRIu64
            " udp_queries_coalesced=%" PRIu64
            " upstream_ok=%" PRIu64 " upstream_failed=%" PRIu64 " upstream_timeouts=%" PRIu64
            " invalid_queries=%" PRIu64 " invalid_responses=%" PRIu64 " overload=%" PRIu64
            " udp_truncated=%" PRIu64 " tcp_cancelled_upstream=%" PRIu64
            " http1_responses=%" PRIu64 " http2_responses=%" PRIu64
            " new_connections=%" PRIu64 " reused_requests=%" PRIu64 " easy_handles_reused=%" PRIu64
            " cache_entries=%zu cache_hits=%" PRIu64 " cache_misses=%" PRIu64
            " inflight=%zu max_inflight=%d tcp_clients=%zu max_tcp_clients=%d max_tcp_per_source=%zu"
            " tcp_rejected_source=%" PRIu64 " tcp_rejected_capacity=%" PRIu64
            " blocked_queries=%" PRIu64 " blocked_aliases=%" PRIu64 " blocklist_generation=%" PRIu64
            " blocklist_entries=%zu allowlist_entries=%zu blocklist_bytes=%zu reload_failures=%" PRIu64
            " client_acl_networks=%zu client_denied=%" PRIu64 " source_limited=%" PRIu64
            " max_inflight_per_source=%zu serve_stale_s=%" PRIu64 " stale_answers=%" PRIu64 "\n",
            uptime_ms,bindip,port,metrics_port,primary.loopback_http?"http":"https",http_preference,
            primary.bootstrap?"enabled":"disabled",backup.url?"enabled":"disabled",
            max_host_connections,doh_connect_ms,doh_timeout_ms,failover_primary_share,
            tcp_idle_ms,tcp_io_ms,metrics.queries_satisfied,metrics.udp_queries,metrics.tcp_queries,
            metrics.udp_queries_coalesced,
            metrics.upstream_ok,metrics.upstream_failed,metrics.upstream_timeouts,
            metrics.invalid_queries,metrics.invalid_responses,metrics.overload,metrics.truncated,
            metrics.tcp_cancelled_upstream,metrics.http1,metrics.http2,metrics.requests_new_connections,
            metrics.requests_reused_connections,metrics.easy_handles_reused,
            cache_entries,metrics.cache_hits,metrics.cache_misses,
            active_count,MAX_ACTIVE,tcp_open_count(),MAX_CLIENTS,tcp_max_per_source,
            metrics.tcp_rejected_source,metrics.tcp_rejected_capacity,
            policy_blocked_queries,policy_blocked_aliases,domain_policy?domain_policy->generation:0,
            domain_policy?domain_policy->deny.count:0,domain_policy?domain_policy->allow.count:0,
            domain_policy?domain_policy->bytes:0,policy_reload_failed,
            allow_net_count,metrics.client_denied[0]+metrics.client_denied[1],
            metrics.source_limited[0]+metrics.source_limited[1],source_inflight_limit,
            serve_stale_ms/1000u,metrics.cache_stale_served);
}
static bool append_histogram(char *body,size_t cap,size_t *used,const char *name,
                             const char *label,const char *value,const Histogram *hist) {
#define HIST(...) do {int z=snprintf(body+*used,cap-*used,__VA_ARGS__); \
    if(z<0 || (size_t)z>=cap-*used) {return false;} \
    *used+=(size_t)z;} while(0)
    for(size_t i=0;i<LATENCY_BUCKETS;i++) {
        if(label) {
            HIST("%s_bucket{%s=\"%s\",le=\"%.4g\"} %" PRIu64 "\n",name,label,value,
                 latency_bounds[i],hist->buckets[i]);
        } else {
            HIST("%s_bucket{le=\"%.4g\"} %" PRIu64 "\n",name,latency_bounds[i],hist->buckets[i]);
        }
    }
    if(label) {
        HIST("%s_bucket{%s=\"%s\",le=\"+Inf\"} %" PRIu64 "\n",name,label,value,hist->count);
        HIST("%s_sum{%s=\"%s\"} %.6f\n",name,label,value,hist->sum);
        HIST("%s_count{%s=\"%s\"} %" PRIu64 "\n",name,label,value,hist->count);
    } else {
        HIST("%s_bucket{le=\"+Inf\"} %" PRIu64 "\n",name,hist->count);
        HIST("%s_sum %.6f\n",name,hist->sum);
        HIST("%s_count %" PRIu64 "\n",name,hist->count);
    }
#undef HIST
    return true;
}
static void metric_response(MetricClient *c) {
#define METRIC(...) do {int z=snprintf(c->reply+c->reply_len,sizeof(c->reply)-c->reply_len,__VA_ARGS__); \
    if(z<0 || (size_t)z>=sizeof(c->reply)-c->reply_len) {close_metric(c);return;} \
    c->reply_len+=(size_t)z;} while(0)
    uint64_t policy_now=dnsp_clock_ms(true);
    uint64_t policy_age=domain_policy && policy_now>=domain_policy->loaded_ms?
                        (policy_now-domain_policy->loaded_ms)/1000u:0;
    char body[METRICS_BODY_MAX];size_t used=0;int n;
    n=snprintf(body+used,sizeof(body)-used,
        "# HELP dnsp_queries_total Client DNS queries submitted, by client transport.\n"
        "# TYPE dnsp_queries_total counter\n"
        "dnsp_queries_total{transport=\"udp\"} %llu\n"
        "dnsp_queries_total{transport=\"tcp\"} %llu\n"
        "# HELP dnsp_queries_satisfied_total Complete NOERROR and NXDOMAIN replies written to client sockets.\n"
        "# TYPE dnsp_queries_satisfied_total counter\n"
        "dnsp_queries_satisfied_total %" PRIu64 "\n"
        "# HELP dnsp_cache_hits_total Client queries answered from the answer cache.\n"
        "# TYPE dnsp_cache_hits_total counter\n"
        "dnsp_cache_hits_total %" PRIu64 "\n"
        "# HELP dnsp_cache_misses_total Cacheable client queries that needed an upstream request.\n"
        "# TYPE dnsp_cache_misses_total counter\n"
        "dnsp_cache_misses_total %" PRIu64 "\n"
        "# HELP dnsp_udp_queries_coalesced_total UDP datagrams that joined an active upstream transfer, including retransmits.\n"
        "# TYPE dnsp_udp_queries_coalesced_total counter\n"
        "dnsp_udp_queries_coalesced_total %" PRIu64 "\n"
        "# HELP dnsp_tcp_connections_accepted_total DNS over TCP connections accepted.\n"
        "# TYPE dnsp_tcp_connections_accepted_total counter\n"
        "dnsp_tcp_connections_accepted_total %llu\n"
        "# HELP dnsp_tcp_connections_rejected_total DNS over TCP connections closed at admission, by reason.\n"
        "# TYPE dnsp_tcp_connections_rejected_total counter\n"
        "dnsp_tcp_connections_rejected_total{reason=\"source_limit\"} %" PRIu64 "\n"
        "dnsp_tcp_connections_rejected_total{reason=\"capacity\"} %" PRIu64 "\n"
        "# HELP dnsp_tcp_connections_closed_total DNS over TCP connections closed.\n"
        "# TYPE dnsp_tcp_connections_closed_total counter\n"
        "dnsp_tcp_connections_closed_total %llu\n"
        "# HELP dnsp_tcp_keepalive_queries_total Queries received on an already used DNS over TCP connection.\n"
        "# TYPE dnsp_tcp_keepalive_queries_total counter\n"
        "dnsp_tcp_keepalive_queries_total %llu\n"
        "# HELP dnsp_tcp_pipeline_buffered_total Queries buffered behind an earlier query on one TCP connection.\n"
        "# TYPE dnsp_tcp_pipeline_buffered_total counter\n"
        "dnsp_tcp_pipeline_buffered_total %llu\n"
        "# HELP dnsp_tcp_half_closes_total TCP connections whose client closed its sending side.\n"
        "# TYPE dnsp_tcp_half_closes_total counter\n"
        "dnsp_tcp_half_closes_total %llu\n"
        "# HELP dnsp_tcp_idle_timeouts_total TCP connections closed after waiting idle for a query.\n"
        "# TYPE dnsp_tcp_idle_timeouts_total counter\n"
        "dnsp_tcp_idle_timeouts_total %llu\n",
        (unsigned long long)metrics.udp_queries, (unsigned long long)metrics.tcp_queries, metrics.queries_satisfied,
        metrics.cache_hits, metrics.cache_misses, metrics.udp_queries_coalesced,
        (unsigned long long)metrics.tcp_accepted, metrics.tcp_rejected_source, metrics.tcp_rejected_capacity,
        (unsigned long long)metrics.tcp_closed, (unsigned long long)metrics.tcp_keepalive_queries,
        (unsigned long long)metrics.tcp_pipeline_buffered, (unsigned long long)metrics.tcp_half_closes,
        (unsigned long long)metrics.tcp_idle_timeouts);
    if(n<0 || (size_t)n>=sizeof(body)-used) {close_metric(c);return;}
    used+=(size_t)n;
    n=snprintf(body+used,sizeof(body)-used,
        "# HELP dnsp_tcp_io_timeouts_total TCP connections closed after a frame read or write deadline.\n"
        "# TYPE dnsp_tcp_io_timeouts_total counter\n"
        "dnsp_tcp_io_timeouts_total %llu\n"
        "# HELP dnsp_tcp_cancelled_upstream_total Upstream requests cancelled because their TCP client disconnected.\n"
        "# TYPE dnsp_tcp_cancelled_upstream_total counter\n"
        "dnsp_tcp_cancelled_upstream_total %llu\n"
        "# HELP dnsp_upstream_requests_total Upstream DoH requests submitted.\n"
        "# TYPE dnsp_upstream_requests_total counter\n"
        "dnsp_upstream_requests_total %llu\n"
        "# HELP dnsp_upstream_success_total Upstream DoH requests that produced a valid DNS reply.\n"
        "# TYPE dnsp_upstream_success_total counter\n"
        "dnsp_upstream_success_total %llu\n"
        "# HELP dnsp_upstream_failures_total Upstream DoH requests that failed, including timeouts.\n"
        "# TYPE dnsp_upstream_failures_total counter\n"
        "dnsp_upstream_failures_total %llu\n"
        "# HELP dnsp_upstream_timeouts_total Upstream DoH requests that reached their deadline.\n"
        "# TYPE dnsp_upstream_timeouts_total counter\n"
        "dnsp_upstream_timeouts_total %llu\n"
        "# HELP dnsp_upstream_endpoint_requests_total Upstream attempts submitted, by endpoint role.\n"
        "# TYPE dnsp_upstream_endpoint_requests_total counter\n"
        "dnsp_upstream_endpoint_requests_total{role=\"primary\"} %" PRIu64 "\n"
        "dnsp_upstream_endpoint_requests_total{role=\"backup\"} %" PRIu64 "\n"
        "# HELP dnsp_upstream_endpoint_replies_total Valid upstream replies, by endpoint role.\n"
        "# TYPE dnsp_upstream_endpoint_replies_total counter\n"
        "dnsp_upstream_endpoint_replies_total{role=\"primary\"} %" PRIu64 "\n"
        "dnsp_upstream_endpoint_replies_total{role=\"backup\"} %" PRIu64 "\n"
        "# HELP dnsp_upstream_endpoint_failures_total Failed upstream attempts, by endpoint role.\n"
        "# TYPE dnsp_upstream_endpoint_failures_total counter\n"
        "dnsp_upstream_endpoint_failures_total{role=\"primary\"} %" PRIu64 "\n"
        "dnsp_upstream_endpoint_failures_total{role=\"backup\"} %" PRIu64 "\n"
        "# HELP dnsp_invalid_queries_total Client queries rejected as malformed.\n"
        "# TYPE dnsp_invalid_queries_total counter\n"
        "dnsp_invalid_queries_total %llu\n"
        "# HELP dnsp_invalid_responses_total Upstream replies rejected as invalid.\n"
        "# TYPE dnsp_invalid_responses_total counter\n"
        "dnsp_invalid_responses_total %llu\n"
        "# HELP dnsp_overload_total Queries answered SERVFAIL because capacity or setup failed.\n"
        "# TYPE dnsp_overload_total counter\n"
        "dnsp_overload_total %llu\n",
        (unsigned long long)metrics.tcp_io_timeouts, (unsigned long long)metrics.tcp_cancelled_upstream,
        (unsigned long long)metrics.upstream_requests, (unsigned long long)metrics.upstream_ok,
        (unsigned long long)metrics.upstream_failed, (unsigned long long)metrics.upstream_timeouts, primary.requests,
        backup.requests, primary.replies, backup.replies, primary.failures, backup.failures,
        (unsigned long long)metrics.invalid_queries, (unsigned long long)metrics.invalid_responses,
        (unsigned long long)metrics.overload);
    if(n<0 || (size_t)n>=sizeof(body)-used) {close_metric(c);return;}
    used+=(size_t)n;
    n=snprintf(body+used,sizeof(body)-used,
        "# HELP dnsp_truncated_responses_total UDP replies sent with the TC bit set.\n"
        "# TYPE dnsp_truncated_responses_total counter\n"
        "dnsp_truncated_responses_total %llu\n"
        "# HELP dnsp_upstream_new_connections_total Upstream requests that opened a new connection.\n"
        "# TYPE dnsp_upstream_new_connections_total counter\n"
        "dnsp_upstream_new_connections_total %llu\n"
        "# HELP dnsp_upstream_reused_requests_total Upstream requests that reused a connection.\n"
        "# TYPE dnsp_upstream_reused_requests_total counter\n"
        "dnsp_upstream_reused_requests_total %llu\n"
        "# HELP dnsp_upstream_easy_handles_reused_total Transfers that took a reset easy handle from the idle pool.\n"
        "# TYPE dnsp_upstream_easy_handles_reused_total counter\n"
        "dnsp_upstream_easy_handles_reused_total %" PRIu64 "\n"
        "# HELP dnsp_upstream_http_responses_total Upstream responses, by negotiated HTTP version.\n"
        "# TYPE dnsp_upstream_http_responses_total counter\n"
        "dnsp_upstream_http_responses_total{version=\"1\"} %llu\n"
        "dnsp_upstream_http_responses_total{version=\"2\"} %llu\n"
        "dnsp_upstream_http_responses_total{version=\"3\"} %llu\n"
        "# HELP dnsp_curl_socket_callbacks_total libcurl socket callbacks handled by the event loop.\n"
        "# TYPE dnsp_curl_socket_callbacks_total counter\n"
        "dnsp_curl_socket_callbacks_total %llu\n"
        "# HELP dnsp_curl_timer_callbacks_total libcurl timer callbacks handled by the event loop.\n"
        "# TYPE dnsp_curl_timer_callbacks_total counter\n"
        "dnsp_curl_timer_callbacks_total %llu\n"
        "# HELP dnsp_curl_timer_fires_total libcurl timers that expired.\n"
        "# TYPE dnsp_curl_timer_fires_total counter\n"
        "dnsp_curl_timer_fires_total %llu\n"
        "# HELP dnsp_queries_inflight Logical queries waiting for an upstream reply.\n"
        "# TYPE dnsp_queries_inflight gauge\n"
        "dnsp_queries_inflight %zu\n"
        "# HELP dnsp_tcp_clients Open DNS over TCP client connections.\n"
        "# TYPE dnsp_tcp_clients gauge\n"
        "dnsp_tcp_clients %zu\n"
        "# HELP dnsp_curl_socket_watches Sockets currently watched on behalf of libcurl.\n"
        "# TYPE dnsp_curl_socket_watches gauge\n"
        "dnsp_curl_socket_watches %zu\n"
        "# HELP dnsp_blocked_queries_total Queries answered locally by a blocklist rule.\n"
        "# TYPE dnsp_blocked_queries_total counter\n"
        "dnsp_blocked_queries_total %" PRIu64 "\n"
        "# HELP dnsp_blocked_aliases_total Upstream replies replaced because an alias target matched a blocklist rule.\n"
        "# TYPE dnsp_blocked_aliases_total counter\n"
        "dnsp_blocked_aliases_total %" PRIu64 "\n",
        (unsigned long long)metrics.truncated, (unsigned long long)metrics.requests_new_connections,
        (unsigned long long)metrics.requests_reused_connections, metrics.easy_handles_reused,
        (unsigned long long)metrics.http1, (unsigned long long)metrics.http2, (unsigned long long)metrics.http3,
        (unsigned long long)metrics.socket_callbacks, (unsigned long long)metrics.timer_callbacks,
        (unsigned long long)metrics.timer_fires, active_count-parallel_backups(), tcp_open_count(),
        curl_socket_count, policy_blocked_queries, policy_blocked_aliases);
    if(n<0 || (size_t)n>=sizeof(body)-used) {close_metric(c);return;}
    used+=(size_t)n;
    n=snprintf(body+used,sizeof(body)-used,
        "# HELP dnsp_blocklist_entries Loaded policy rules, by action.\n"
        "# TYPE dnsp_blocklist_entries gauge\n"
        "dnsp_blocklist_entries{action=\"deny\"} %zu\n"
        "dnsp_blocklist_entries{action=\"allow\"} %zu\n"
        "# HELP dnsp_blocklist_generation Generation number of the loaded policy set.\n"
        "# TYPE dnsp_blocklist_generation gauge\n"
        "dnsp_blocklist_generation %" PRIu64 "\n"
        "# HELP dnsp_blocklist_memory_bytes Memory used by the loaded policy set.\n"
        "# TYPE dnsp_blocklist_memory_bytes gauge\n"
        "dnsp_blocklist_memory_bytes %zu\n"
        "# HELP dnsp_blocklist_age_seconds Seconds since the policy set was loaded.\n"
        "# TYPE dnsp_blocklist_age_seconds gauge\n"
        "dnsp_blocklist_age_seconds %" PRIu64 "\n"
        "# HELP dnsp_blocklist_reload_success_total Policy reloads that were applied.\n"
        "# TYPE dnsp_blocklist_reload_success_total counter\n"
        "dnsp_blocklist_reload_success_total %" PRIu64 "\n"
        "# HELP dnsp_blocklist_reload_failures_total Policy reloads that were rejected.\n"
        "# TYPE dnsp_blocklist_reload_failures_total counter\n"
        "dnsp_blocklist_reload_failures_total %" PRIu64 "\n",
        domain_policy?domain_policy->deny.count:0, domain_policy?domain_policy->allow.count:0,
        domain_policy?domain_policy->generation:0, domain_policy?domain_policy->bytes:0, policy_age,
        policy_reload_ok, policy_reload_failed);
    if(n<0 || (size_t)n>=sizeof(body)-used) {close_metric(c);return;}
    used+=(size_t)n;
    const curl_version_info_data *build=curl_version_info(CURLVERSION_NOW);
    unsigned curl_number=build?build->version_num:0;
    bool h2=build && (build->features&CURL_VERSION_HTTP2),h3=false;
#ifdef CURL_VERSION_HTTP3
    h3=build && (build->features&CURL_VERSION_HTTP3);
#endif
    int extra=snprintf(body+used,sizeof(body)-used,
        "# HELP dnsp_build_info Daemon and libcurl version and the built HTTP/2 and HTTP/3 capabilities.\n"
        "# TYPE dnsp_build_info gauge\n"
        "dnsp_build_info{version=\"%s\",libcurl=\"%u.%u.%u\",http2=\"%s\",http3=\"%s\"} 1\n"
        "# HELP dnsp_upstream_hedges_started_total Parallel backup attempts started by hedging.\n"
        "# TYPE dnsp_upstream_hedges_started_total counter\n"
        "dnsp_upstream_hedges_started_total %" PRIu64 "\n"
        "# HELP dnsp_upstream_hedges_suppressed_total Hedges not started because of capacity or setup failures.\n"
        "# TYPE dnsp_upstream_hedges_suppressed_total counter\n"
        "dnsp_upstream_hedges_suppressed_total %" PRIu64 "\n"
        "# HELP dnsp_upstream_hedges_cancelled_total Losing hedge attempts that were cancelled.\n"
        "# TYPE dnsp_upstream_hedges_cancelled_total counter\n"
        "dnsp_upstream_hedges_cancelled_total %" PRIu64 "\n"
        "# HELP dnsp_upstream_hedge_wins_total Validated replies that won a launched race, by endpoint role.\n"
        "# TYPE dnsp_upstream_hedge_wins_total counter\n"
        "dnsp_upstream_hedge_wins_total{role=\"primary\"} %" PRIu64 "\n"
        "dnsp_upstream_hedge_wins_total{role=\"backup\"} %" PRIu64 "\n"
        "# HELP dnsp_upstream_hedges_inflight Extra parallel attempts in flight.\n"
        "# TYPE dnsp_upstream_hedges_inflight gauge\n"
        "dnsp_upstream_hedges_inflight %zu\n"
        "# HELP dnsp_edns_options_stripped_total EDNS options removed from client queries before they reach the upstream, by option.\n"
        "# TYPE dnsp_edns_options_stripped_total counter\n"
        "dnsp_edns_options_stripped_total{option=\"ecs\"} %" PRIu64 "\n"
        "dnsp_edns_options_stripped_total{option=\"cookie\"} %" PRIu64 "\n",
        DNSP_VERSION,(curl_number>>16)&255u,(curl_number>>8)&255u,curl_number&255u,
        h2?"yes":"no",h3?"yes":"no",metrics.hedges_started,metrics.hedges_suppressed,
        metrics.hedges_cancelled,metrics.hedge_primary_wins,metrics.hedge_backup_wins,parallel_backups(),
        metrics.edns_ecs_stripped,metrics.edns_cookies_stripped);
    if(extra<0 || (size_t)extra>=sizeof(body)-used) {close_metric(c);return;}
    used+=(size_t)extra;
    extra=snprintf(body+used,sizeof(body)-used,
        "# HELP dnsp_client_denied_total Client connections or datagrams refused by --allow-client.\n"
        "# TYPE dnsp_client_denied_total counter\n"
        "dnsp_client_denied_total{transport=\"udp\"} %" PRIu64 "\n"
        "dnsp_client_denied_total{transport=\"tcp\"} %" PRIu64 "\n"
        "# HELP dnsp_queries_source_limited_total Queries answered SERVFAIL because their source held its share of request slots.\n"
        "# TYPE dnsp_queries_source_limited_total counter\n"
        "dnsp_queries_source_limited_total{transport=\"udp\"} %" PRIu64 "\n"
        "dnsp_queries_source_limited_total{transport=\"tcp\"} %" PRIu64 "\n"
        "# HELP dnsp_client_acl_networks Configured --allow-client networks; 0 serves every source.\n"
        "# TYPE dnsp_client_acl_networks gauge\n"
        "dnsp_client_acl_networks %zu\n"
        "# HELP dnsp_queries_per_source_capacity Request slots one IPv4 address or IPv6 /64 may hold.\n"
        "# TYPE dnsp_queries_per_source_capacity gauge\n"
        "dnsp_queries_per_source_capacity %zu\n"
        "# HELP dnsp_cache_stale_answers_total Expired cache entries served because the upstream failed (--serve-stale).\n"
        "# TYPE dnsp_cache_stale_answers_total counter\n"
        "dnsp_cache_stale_answers_total %" PRIu64 "\n"
        "# HELP dnsp_cache_stale_window_seconds How long past expiry an entry may be served stale; 0 disables.\n"
        "# TYPE dnsp_cache_stale_window_seconds gauge\n"
        "dnsp_cache_stale_window_seconds %" PRIu64 "\n",
        metrics.client_denied[0],metrics.client_denied[1],metrics.source_limited[0],
        metrics.source_limited[1],allow_net_count,source_inflight_limit,
        metrics.cache_stale_served,serve_stale_ms/1000u);
    if(extra<0 || (size_t)extra>=sizeof(body)-used) {close_metric(c);return;}
    used+=(size_t)extra;
    extra=snprintf(body+used,sizeof(body)-used,
        "# HELP dnsp_upstream_failovers_total Queries retried on the backup upstream after the primary failed, by cause.\n"
        "# TYPE dnsp_upstream_failovers_total counter\n"
        "dnsp_upstream_failovers_total{reason=\"%s\"} %" PRIu64 "\n"
        "dnsp_upstream_failovers_total{reason=\"%s\"} %" PRIu64 "\n"
        "dnsp_upstream_failovers_total{reason=\"%s\"} %" PRIu64 "\n",
        failover_labels[0],metrics.failovers[0],failover_labels[1],metrics.failovers[1],
        failover_labels[2],metrics.failovers[2]);
    if(extra<0 || (size_t)extra>=sizeof(body)-used) {close_metric(c);return;}
    used+=(size_t)extra;
    extra=snprintf(body+used,sizeof(body)-used,
        "# HELP dnsp_cache_lookups_total Lookups of cacheable queries, by question type and result.\n"
        "# TYPE dnsp_cache_lookups_total counter\n");
    if(extra<0 || (size_t)extra>=sizeof(body)-used) {close_metric(c);return;}
    used+=(size_t)extra;
    for(size_t i=0;i<CACHE_QTYPES;i++)
        for(int hit=0;hit<2;hit++) {
            extra=snprintf(body+used,sizeof(body)-used,
                "dnsp_cache_lookups_total{qtype=\"%s\",result=\"%s\"} %" PRIu64 "\n",
                cache_qtype_labels[i],hit?"hit":"miss",metrics.cache_lookups[i][hit]);
            if(extra<0 || (size_t)extra>=sizeof(body)-used) {close_metric(c);return;}
            used+=(size_t)extra;
        }
    extra=snprintf(body+used,sizeof(body)-used,
        "# HELP dnsp_cache_evictions_total Live or servable cache entries replaced to make room, by evicted question type.\n"
        "# TYPE dnsp_cache_evictions_total counter\n");
    if(extra<0 || (size_t)extra>=sizeof(body)-used) {close_metric(c);return;}
    used+=(size_t)extra;
    for(size_t i=0;i<CACHE_QTYPES;i++) {
        extra=snprintf(body+used,sizeof(body)-used,"dnsp_cache_evictions_total{qtype=\"%s\"} %" PRIu64 "\n",
                       cache_qtype_labels[i],metrics.cache_evictions[i]);
        if(extra<0 || (size_t)extra>=sizeof(body)-used) {close_metric(c);return;}
        used+=(size_t)extra;
    }
    extra=snprintf(body+used,sizeof(body)-used,
        "# HELP dnsp_client_responses_total DNS replies fully written to clients, by wire response code.\n"
        "# TYPE dnsp_client_responses_total counter\n");
    if(extra<0 || (size_t)extra>=sizeof(body)-used) {close_metric(c);return;}
    used+=(size_t)extra;
    for(size_t i=0;i<RCODE_BUCKETS;i++) {
        extra=snprintf(body+used,sizeof(body)-used,"dnsp_client_responses_total{rcode=\"%s\"} %" PRIu64 "\n",
                       rcode_labels[i],metrics.client_rcodes[i]);
        if(extra<0 || (size_t)extra>=sizeof(body)-used) {close_metric(c);return;}
        used+=(size_t)extra;
    }
    extra=snprintf(body+used,sizeof(body)-used,
        "# HELP dnsp_client_duration_seconds Time from complete client request to its written DNS reply.\n"
        "# TYPE dnsp_client_duration_seconds histogram\n");
    if(extra<0 || (size_t)extra>=sizeof(body)-used) {close_metric(c);return;}
    used+=(size_t)extra;
    if(!append_histogram(body,sizeof(body),&used,"dnsp_client_duration_seconds","transport","udp",&metrics.client_latency[0]) ||
       !append_histogram(body,sizeof(body),&used,"dnsp_client_duration_seconds","transport","tcp",&metrics.client_latency[1])) {
        close_metric(c);return;
    }
    extra=snprintf(body+used,sizeof(body)-used,
        "# HELP dnsp_upstream_duration_seconds Duration of each completed upstream attempt.\n"
        "# TYPE dnsp_upstream_duration_seconds histogram\n");
    if(extra<0 || (size_t)extra>=sizeof(body)-used) {close_metric(c);return;}
    used+=(size_t)extra;
    if(!append_histogram(body,sizeof(body),&used,"dnsp_upstream_duration_seconds",NULL,NULL,&metrics.upstream_latency)) {
        close_metric(c);return;
    }
    extra=snprintf(body+used,sizeof(body)-used,
        "# HELP dnsp_upstream_phase_duration_seconds Time spent in observed upstream transfer phases.\n"
        "# TYPE dnsp_upstream_phase_duration_seconds histogram\n");
    if(extra<0 || (size_t)extra>=sizeof(body)-used) {close_metric(c);return;}
    used+=(size_t)extra;
    for(size_t phase=0;phase<PHASE_COUNT;phase++) {
        if(!append_histogram(body,sizeof(body),&used,"dnsp_upstream_phase_duration_seconds","phase",
                             phase_labels[phase],&metrics.upstream_phase[phase])) {
            close_metric(c);return;
        }
    }
    uint64_t uptime_now=clock_ms();
    extra=snprintf(body+used,sizeof(body)-used,
        "# HELP dnsp_uptime_seconds Monotonic seconds since resolver listeners were initialized.\n"
        "# TYPE dnsp_uptime_seconds gauge\n"
        "dnsp_uptime_seconds %.3f\n"
        "# HELP dnsp_cache_entries Live unexpired entries in the 2-way set-associative answer cache.\n"
        "# TYPE dnsp_cache_entries gauge\n"
        "dnsp_cache_entries %zu\n"
        "# HELP dnsp_cache_capacity Configured answer-cache slots; zero disables caching.\n"
        "# TYPE dnsp_cache_capacity gauge\n"
        "dnsp_cache_capacity %zu\n"
        "# HELP dnsp_queries_capacity Shared active-request slots, including parallel backup attempts.\n"
        "# TYPE dnsp_queries_capacity gauge\n"
        "dnsp_queries_capacity %d\n"
        "# HELP dnsp_upstream_attempts_inflight Active upstream attempts, including parallel backups.\n"
        "# TYPE dnsp_upstream_attempts_inflight gauge\n"
        "dnsp_upstream_attempts_inflight %zu\n"
        "# HELP dnsp_tcp_clients_capacity Maximum simultaneous DNS TCP clients.\n"
        "# TYPE dnsp_tcp_clients_capacity gauge\n"
        "dnsp_tcp_clients_capacity %d\n"
        "# HELP dnsp_upstream_duration_max_seconds Longest completed upstream attempt since startup.\n"
        "# TYPE dnsp_upstream_duration_max_seconds gauge\n"
        "dnsp_upstream_duration_max_seconds %.6f\n"
        "# HELP dnsp_client_duration_max_seconds Longest fully written client reply since startup.\n"
        "# TYPE dnsp_client_duration_max_seconds gauge\n"
        "dnsp_client_duration_max_seconds{transport=\"udp\"} %.6f\n"
        "dnsp_client_duration_max_seconds{transport=\"tcp\"} %.6f\n",
        uptime_now>=resolver_started_ms?(double)(uptime_now-resolver_started_ms)/1000.0:0.0,
        cache_live_count(policy_now),cache_entries,MAX_ACTIVE,active_count,MAX_CLIENTS,
        metrics.upstream_latency.max,metrics.client_latency[0].max,metrics.client_latency[1].max);
    if(extra<0 || (size_t)extra>=sizeof(body)-used) {close_metric(c);return;}
    used+=(size_t)extra;
    n=(int)used;
    METRIC("HTTP/1.1 200 OK\r\nContent-Type: text/plain; version=0.0.4\r\n"
           "Connection: close\r\nContent-Length: %d\r\n\r\n",n);
    METRIC("%s",body);
#undef METRIC
}
static void metric_io(MetricClient *c,short events) {
    if(c->fd==DNSP_BAD_SOCKET) return;
    if(!c->reply_len && (events&POLLIN)) {
        dnsp_ssize_t n=dnsp_recv(c->fd,c->request+c->have,sizeof(c->request)-c->have);
        if(n<=0) {if(n==0 || (!dnsp_socket_retry())) close_metric(c);return;}
        c->have+=(size_t)n;c->last_ms=clock_ms();
        if(c->have>=sizeof(c->request)) {close_metric(c);return;}
        c->request[c->have]=0;
        if(strstr(c->request,"\r\n\r\n")) {
            if(strncmp(c->request,"GET /metrics HTTP/1.",19)==0) metric_response(c);
            else close_metric(c); /* loopback-only diagnostic endpoint */
        }
    }
    if(c->fd!=DNSP_BAD_SOCKET && c->reply_len && (events&POLLOUT)) {
        dnsp_ssize_t n=dnsp_send(c->fd,c->reply+c->sent,c->reply_len-c->sent);
        if(n>0) {c->sent+=(size_t)n;c->last_ms=clock_ms();}
        else if(n<0 && dnsp_socket_retry()) return;
        else {close_metric(c);return;}
        if(c->sent==c->reply_len) close_metric(c);
    }
}
static void accept_tcp(dnsp_socket_t server,bool is_metrics) {
    for(int i=0;i<16;i++) {
        struct sockaddr_storage peer={0};
        dnsp_socklen_t peer_len=sizeof(peer);
        dnsp_socket_t fd=accept(server,(struct sockaddr*)&peer,&peer_len);
        if(fd==DNSP_BAD_SOCKET) break;
        if(nonblock(fd)<0) {dnsp_close(fd);continue;}
        if(!is_metrics && !client_allowed(&peer)) {metrics.client_denied[1]++;dnsp_close(fd);continue;}
        if(is_metrics) {
            size_t j=0;while(j<MAX_METRICS_CLIENTS && metric_clients[j].fd!=DNSP_BAD_SOCKET) j++;
            if(j==MAX_METRICS_CLIENTS) dnsp_close(fd);
            else {uint64_t g=metric_clients[j].generation+1;
                  metric_clients[j]=(MetricClient){.fd=fd,.generation=g,.last_ms=clock_ms()};}
        } else {
            size_t slot=MAX_CLIENTS,from_source=0;
            for(size_t j=0;j<MAX_CLIENTS;j++) {
                if(clients[j].fd==DNSP_BAD_SOCKET) {
                    if(slot==MAX_CLIENTS) slot=j;
                } else if(dnsp_same_tcp_source(&clients[j].source,&peer)) from_source++;
            }
            if(from_source>=tcp_max_per_source) {
                metrics.tcp_rejected_source++;
                dnsp_close(fd);
            } else if(slot==MAX_CLIENTS) {
                metrics.tcp_rejected_capacity++;
                dnsp_close(fd);
            } else {
                uint64_t g=clients[slot].generation+1;
                clients[slot]=(Client){.fd=fd,.source=peer,.generation=g,.idle_since_ms=clock_ms()};
                metrics.tcp_accepted++;
            }
        }
    }
}
typedef enum {P_UDP,P_TCP_LISTEN,P_METRIC_LISTEN,P_TCP_CLIENT,P_METRIC_CLIENT,P_CURL} PollType;
typedef struct {PollType kind;size_t idx;uint64_t generation;} PollItem;
static uint64_t tcp_deadline(const Client *c,uint64_t idle_ms) {
    if(c->frame_deadline && (!c->write_deadline || c->frame_deadline<c->write_deadline))
        return c->frame_deadline;
    if(c->write_deadline) return c->write_deadline;
    if(c->inflight) return 0; /* libcurl owns the in-flight deadline */
    return c->idle_since_ms+idle_ms;
}
static void expire_clients(uint64_t now,uint64_t idle_ms) {
    for(size_t i=0;i<MAX_CLIENTS;i++) if(clients[i].fd!=DNSP_BAD_SOCKET) {
        Client *c=&clients[i];
        if(!tcp_events(c) && dnsp_paused_tcp_reset(c->fd)) {close_client(c);continue;}
        uint64_t deadline=tcp_deadline(c,idle_ms);
        if(!deadline || now<deadline) continue;
        if(c->frame_deadline || c->write_deadline) metrics.tcp_io_timeouts++;
        else metrics.tcp_idle_timeouts++;
        close_client(c);
    }
    for(size_t i=0;i<MAX_METRICS_CLIENTS;i++) if(metric_clients[i].fd!=DNSP_BAD_SOCKET &&
       now-metric_clients[i].last_ms>METRICS_IDLE_MS) close_metric(&metric_clients[i]);
}
/* One CURLOPT_RESOLVE entry per origin: a later entry for the same host:port
 * would replace the earlier one. Require numeric, unscoped addresses. */
static bool configure_bootstrap(Upstream *endpoint,const char *addresses) {
    struct in_addr addr4;
    struct in6_addr addr6;
    if(endpoint->host[0]=='[' || inet_pton(AF_INET,endpoint->host,&addr4)==1) return false;
    char entry[1024];
    int n=snprintf(entry,sizeof(entry),"%s:%s:",endpoint->host,endpoint->port);
    if(n<0 || (size_t)n>=sizeof(entry)) return false;
    size_t used=(size_t)n,count=0;
    const char *part=addresses;
    for(;;) {
        const char *comma=strchr(part,',');
        size_t len=comma?(size_t)(comma-part):strlen(part);
        char ip[INET6_ADDRSTRLEN];
        if(!len || len>=sizeof(ip) || ++count>8) return false;
        memcpy(ip,part,len);ip[len]='\0';
        /* Some inet_pton implementations accept IPv6 zone identifiers. */
        if(strchr(ip,'%')) return false;
        bool ipv6=inet_pton(AF_INET6,ip,&addr6)==1;
        if(!ipv6 && inet_pton(AF_INET,ip,&addr4)!=1) return false;
        n=snprintf(entry+used,sizeof(entry)-used,"%s%s%s%s",count==1?"":",",
                   ipv6?"[":"",ip,ipv6?"]":"");
        if(n<0 || (size_t)n>=sizeof(entry)-used) return false;
        used+=(size_t)n;
        if(!comma) break;
        part=comma+1;
    }
    endpoint->bootstrap=curl_slist_append(NULL,entry);
    return endpoint->bootstrap!=NULL;
}
static bool configure_upstream(Upstream *endpoint,const char *bootstrap_address) {
    CURLU *url=curl_url();
    char *scheme=NULL;
    if(!url) return false;
    bool ok=curl_url_set(url,CURLUPART_URL,endpoint->url,0)==CURLUE_OK &&
            curl_url_get(url,CURLUPART_SCHEME,&scheme,0)==CURLUE_OK &&
            curl_url_get(url,CURLUPART_HOST,&endpoint->host,0)==CURLUE_OK &&
            curl_url_get(url,CURLUPART_PORT,&endpoint->port,CURLU_DEFAULT_PORT)==CURLUE_OK;
    if(ok && !strcasecmp(scheme,"https")) {
        if(bootstrap_address) ok=configure_bootstrap(endpoint,bootstrap_address);
    } else {
        endpoint->loopback_http=ok && !strcasecmp(scheme,"http") && !strcmp(endpoint->host,"127.0.0.1");
        ok=endpoint->loopback_http && !bootstrap_address;
    }
    curl_free(scheme);curl_url_cleanup(url);
    return ok;
}
static bool configure_upstreams(const char *primary_address,const char *backup_address,bool prefer_h3) {
    if(!configure_upstream(&primary,primary_address)) {
        if(primary_address) fprintf(stderr,"--bootstrap-address requires 1..8 comma-separated numeric IPs and an HTTPS upstream hostname\n");
        else fprintf(stderr,"invalid upstream (only HTTPS or loopback HTTP test endpoint)\n");
        return false;
    }
    if(backup.url) {
        if(!configure_upstream(&backup,backup_address)) {
            fprintf(stderr,"invalid --backup-upstream or --backup-bootstrap-address\n");
            return false;
        }
        /* The shared libcurl DNS and connection caches use host and port. */
        size_t a=strlen(primary.host),b=strlen(backup.host);
        if(a && primary.host[a-1]=='.') a--;
        if(b && backup.host[b-1]=='.') b--;
        if(a==b && !strncasecmp(primary.host,backup.host,a) &&
           strtoul(primary.port,NULL,10)==strtoul(backup.port,NULL,10)) {
            fprintf(stderr,"--backup-upstream requires a different host or port from the primary\n");
            return false;
        }
    }
    if(prefer_h3 && (primary.loopback_http || (backup.url && backup.loopback_http))) {
        fprintf(stderr,"--upstream-http=prefer-h3 requires an HTTPS upstream for each configured endpoint\n");
        return false;
    }
    return true;
}
static void free_upstreams(void) {
    curl_slist_free_all(primary.bootstrap);curl_slist_free_all(backup.bootstrap);
    curl_free(primary.host);curl_free(primary.port);
    curl_free(backup.host);curl_free(backup.port);
}
static long parse_range(const char *s,long min,long max) {
    char *end=NULL;errno=0;long v=strtol(s,&end,10);
    return errno || end==s || *end || v<min || v>max ? -1 : v;
}
static void usage(FILE *stream,const char *program) {
    fprintf(stream,"Usage: %s [options]\n"
            "  -l IP                       DNS bind address; repeat up to 8 times (default 127.0.0.1)\n"
            "  -p PORT                     UDP/TCP DNS port, 1..65535 (default 5300)\n"
            "  -s URL                      Upstream DoH URL (default https://cloudflare-dns.com/dns-query)\n"
            "  --backup-upstream URL        Optional DoH endpoint for transport failover\n"
            "  --failover-primary-share PCT  Primary budget before failover, 1..99 (default 50)\n"
            "  --upstream-hedge-ms MS       Delayed parallel backup, 0 disables (default 0)\n"
            "  --backup-bootstrap-address IP  Numeric IP or comma-separated list for the backup HTTPS upstream\n"
            "  -m PORT                     Loopback metrics port, 1..65535 (default disabled)\n"
            "  --bootstrap-address IP      Numeric IP or comma-separated list for the HTTPS upstream\n"
            "  --doh-zero-id                Use DNS ID 0 for eligible HTTPS requests (opt-in)\n"
            "  --edns-padding               Pad eligible upstream HTTPS DNS queries to 128-byte blocks\n"
            "  --forward-ecs                Forward client EDNS Client Subnet options (stripped by default)\n"
            "  --ca-file PEM                CA bundle for upstream TLS verification\n"
            "  --upstream-http MODE          auto (default) or prefer-h3 (HTTPS with fallback)\n"
            "  --max-host-connections N     Upstream connections, 1..16 (default 8)\n"
            "  --allow-client CIDR          Serve only these client networks (repeatable, default all)\n"
            "  --max-inflight-per-source N  Request slots per IPv4 address or IPv6 /64, 1..%d (default %d)\n"
            "  --tcp-max-per-source N       TCP connections per IPv4 address or IPv6 /64, 1..%d (default %d)\n"
            "  --tcp-idle-ms MS             Idle TCP session, %d..%d (default %d)\n"
            "  --tcp-io-ms MS               TCP frame read/write deadline, %d..%d (default %d)\n"
            "  --doh-connect-ms MS          Upstream connection deadline, %d..%d (default %d)\n"
            "  --doh-timeout-ms MS          Total upstream deadline, %d..%d (default %d)\n"
            "  --cache-entries N            In-memory DNS cache slots, 0..%d (default disabled)\n"
            "  --serve-stale SECONDS        Answer from an expired cache entry for up to this long when the\n"
            "                               upstream fails, 0..%d (default 0 = never; needs --cache-entries)\n"
            "  --blocklist FILE             Domain/hosts denylist; repeat up to 64 total files\n"
            "  --allowlist FILE             Domain/hosts exceptions; repeatable\n"
            "  --block-response MODE        refused (default), nxdomain, nodata or null\n"
            "  --blocklist-reload-ms MS     Background file checks, 0 disables (default 5000)\n"
            "  --check-blocklists           Validate lists and exit without opening listeners\n"
            "  --udp-reply-max BYTES        UDP reply cap, 512..%d (default %d)\n"
            "  -V, --version                Show DNSProxy version and libcurl capabilities\n"
            "  -h, --help                   Show this help\n",
            program,MAX_ACTIVE,MAX_ACTIVE*3/4,MAX_CLIENTS,TCP_MAX_PER_SOURCE,MIN_TIMEOUT_MS,MAX_TCP_TIMEOUT_MS,TCP_IDLE_MS,
            MIN_TIMEOUT_MS,MAX_TCP_TIMEOUT_MS,TCP_IO_MS,
            MIN_TIMEOUT_MS,MAX_DOH_TIMEOUT_MS,DOH_CONNECT_MS,
            MIN_TIMEOUT_MS,MAX_DOH_TIMEOUT_MS,DOH_TIMEOUT_MS,CACHE_MAX_ENTRIES,CACHE_STALE_MAX_SECONDS,
            UDP_REPLY_MAX,UDP_REPLY_DEFAULT);
}
static int dnsp_run(int argc,char **argv) {
    const char *bindips[MAX_LISTENERS]={"127.0.0.1"},*bootstrap_address=NULL;
    size_t bind_count=0;
    const char *backup_address=NULL;
    bool prefer_h3=false,check_policy=false,policy_options=false,has_deny=false,primary_share_set=false;
    int port=5300,metrics_port=0;
    int max_host_connections=8;
    primary.url="https://cloudflare-dns.com/dns-query";
    for(int i=1;i<argc;i++) {
        if(!strcmp(argv[i],"--help") || !strcmp(argv[i],"-h")) {usage(stdout,argv[0]);return 0;}
        else if(!strcmp(argv[i],"--version") || !strcmp(argv[i],"-V")) return show_version();
        else if(!strcmp(argv[i],"-l") && i+1<argc) {
            if(bind_count==MAX_LISTENERS) {fprintf(stderr,"too many listen addresses (maximum %d)\n",MAX_LISTENERS);return 2;}
            bindips[bind_count++]=argv[++i];
        }
        else if(!strcmp(argv[i],"-p") && i+1<argc) port=(int)parse_range(argv[++i],1,65535);
        else if(!strcmp(argv[i],"-s") && i+1<argc) primary.url=argv[++i];
        else if(!strcmp(argv[i],"--backup-upstream") && i+1<argc) backup.url=argv[++i];
        else if(!strcmp(argv[i],"--failover-primary-share")) {
            long share=i+1<argc?parse_range(argv[++i],1,99):-1;
            if(share<0) {fprintf(stderr,"invalid --failover-primary-share (1..99)\n");return 2;}
            failover_primary_share=share;primary_share_set=true;
        }
        else if(!strcmp(argv[i],"--upstream-hedge-ms") && i+1<argc) {
            upstream_hedge_ms=parse_range(argv[++i],0,MAX_DOH_TIMEOUT_MS);
            if(upstream_hedge_ms<0) {fprintf(stderr,"invalid --upstream-hedge-ms\n");return 2;}
        }
        else if(!strcmp(argv[i],"--backup-bootstrap-address") && i+1<argc) backup_address=argv[++i];
        else if(!strcmp(argv[i],"--bootstrap-address")) {
            if(i+1==argc) {fprintf(stderr,"--bootstrap-address requires an IPv4 or IPv6 address\n");return 2;}
            bootstrap_address=argv[++i];
        }
        else if(!strcmp(argv[i],"-m") && i+1<argc) metrics_port=(int)parse_range(argv[++i],1,65535);
        else if(!strcmp(argv[i],"--ca-file") && i+1<argc) ca_file=argv[++i];
        else if(!strcmp(argv[i],"--edns-padding")) edns_padding=true;
        else if(!strcmp(argv[i],"--forward-ecs")) forward_ecs=true;
        else if(!strcmp(argv[i],"--doh-zero-id")) doh_zero_id=true;
        else if((!strcmp(argv[i],"--blocklist") || !strcmp(argv[i],"--allowlist")) && i+1<argc) {
            bool allow=!strcmp(argv[i],"--allowlist");
            if(policy_config.count==POLICY_MAX_FILES) {fprintf(stderr,"too many policy files (maximum 64)\n");return 2;}
            policy_config.file[policy_config.count++]=(PolicySource){.path=argv[++i],.allow=allow};
            if(!allow) has_deny=true;
        }
        else if(!strcmp(argv[i],"--check-blocklists")) check_policy=true;
        else if(!strcmp(argv[i],"--block-response") && i+1<argc) {
            const char *mode=argv[++i];policy_options=true;
            if(!strcmp(mode,"refused")) block_mode=BLOCK_REFUSED;
            else if(!strcmp(mode,"nxdomain")) block_mode=BLOCK_NXDOMAIN;
            else if(!strcmp(mode,"nodata")) block_mode=BLOCK_NODATA;
            else if(!strcmp(mode,"null")) block_mode=BLOCK_NULL;
            else {fprintf(stderr,"invalid --block-response\n");return 2;}
        }
        else if(!strcmp(argv[i],"--blocklist-reload-ms") && i+1<argc) {
            long ms=parse_range(argv[++i],0,86400000);policy_options=true;
            if(ms<0 || (ms>0 && ms<100)) {fprintf(stderr,"--blocklist-reload-ms requires 0 or 100..86400000\n");return 2;}
            policy_reload_ms=(uint64_t)ms;
        }
        else if(!strcmp(argv[i],"--upstream-http") ||
                !strncmp(argv[i],"--upstream-http=",sizeof("--upstream-http=")-1)) {
            const char *mode=strchr(argv[i],'=');
            if(mode) mode++;
            else if(i+1<argc) mode=argv[++i];
            if(mode && !strcmp(mode,"prefer-h3")) prefer_h3=true;
            else if(mode && !strcmp(mode,"auto")) prefer_h3=false;
            else {fprintf(stderr,"--upstream-http requires auto or prefer-h3\n");return 2;}
        }
        else if(i+1<argc && (!strcmp(argv[i],"--tcp-idle-ms") || !strcmp(argv[i],"--tcp-io-ms") ||
                            !strcmp(argv[i],"--doh-connect-ms") || !strcmp(argv[i],"--doh-timeout-ms"))) {
            const char *option=argv[i];
            int max=!strncmp(option,"--tcp-",6)?MAX_TCP_TIMEOUT_MS:MAX_DOH_TIMEOUT_MS;
            long value=parse_range(argv[++i],MIN_TIMEOUT_MS,max);
            if(value<0) {
                fprintf(stderr,"invalid %s (%d..%d)\n",option,MIN_TIMEOUT_MS,max);return 2;
            }
            if(!strcmp(option,"--tcp-idle-ms")) tcp_idle_ms=(uint64_t)value;
            else if(!strcmp(option,"--tcp-io-ms")) tcp_io_ms=(uint64_t)value;
            else if(!strcmp(option,"--doh-connect-ms")) doh_connect_ms=value;
            else doh_timeout_ms=value;
        }
        else if(!strcmp(argv[i],"--max-host-connections") && i+1<argc)
            max_host_connections=(int)parse_range(argv[++i],1,16);
        else if(!strcmp(argv[i],"--allow-client") && i+1<argc) {
            const char *text=argv[++i];
            if(allow_net_count==MAX_ALLOW_CLIENTS) {
                fprintf(stderr,"too many --allow-client networks (maximum %d)\n",MAX_ALLOW_CLIENTS);
                return 2;
            }
            if(!parse_client_net(text,&allow_nets[allow_net_count])) {
                fprintf(stderr,"invalid --allow-client (use ADDRESS or ADDRESS/PREFIX)\n");
                return 2;
            }
            allow_net_count++;
        }
        else if(!strcmp(argv[i],"--max-inflight-per-source") && i+1<argc) {
            long value=parse_range(argv[++i],1,MAX_ACTIVE);
            if(value<0) {fprintf(stderr,"invalid --max-inflight-per-source (1..%d)\n",MAX_ACTIVE);return 2;}
            source_inflight_limit=(size_t)value;
        }
        else if(!strcmp(argv[i],"--tcp-max-per-source") && i+1<argc) {
            long value=parse_range(argv[++i],1,MAX_CLIENTS);
            if(value<0) {fprintf(stderr,"invalid --tcp-max-per-source (1..%d)\n",MAX_CLIENTS);return 2;}
            tcp_max_per_source=(size_t)value;
        }
        else if(!strcmp(argv[i],"--udp-reply-max") && i+1<argc) {
            long value=parse_range(argv[++i],512,UDP_REPLY_MAX);
            if(value<0) {fprintf(stderr,"invalid --udp-reply-max (512..%d)\n",UDP_REPLY_MAX);return 2;}
            udp_reply_max=(unsigned)value;
        }
        else if(!strcmp(argv[i],"--cache-entries") && i+1<argc) {
            long value=parse_range(argv[++i],0,CACHE_MAX_ENTRIES);
            if(value<0) {fprintf(stderr,"invalid --cache-entries (0..%d)\n",CACHE_MAX_ENTRIES);return 2;}
            cache_entries=(size_t)value;
        }
        else if(!strcmp(argv[i],"--serve-stale") && i+1<argc) {
            long value=parse_range(argv[++i],0,CACHE_STALE_MAX_SECONDS);
            if(value<0) {fprintf(stderr,"invalid --serve-stale (0..%d seconds)\n",CACHE_STALE_MAX_SECONDS);return 2;}
            serve_stale_ms=(uint64_t)value*1000u;
        }
        else {usage(stderr,argv[0]);return 2;}
    }
    if(serve_stale_ms && !cache_entries) {
        fprintf(stderr,"--serve-stale requires --cache-entries\n");return 2;
    }
    if(!bind_count) bind_count=1;
    if(!has_deny && (policy_config.count || check_policy || policy_options)) {
        fprintf(stderr,"policy options require at least one --blocklist\n");return 2;
    }
    if(check_policy) {
        char error[256];atomic_bool cancel=false;
        if(!init_curl()) return 1;
        Policy *checked=policy_load(&policy_config,&cancel,error);
        if(checked) printf("blocklist_entries=%zu allowlist_entries=%zu memory_bytes=%zu input_entries=%zu\n",
            checked->deny.count,checked->allow.count,checked->bytes,checked->parsed);
        else fprintf(stderr,"blocklist validation failed: %s\n",error);
        int result=checked?0:2;policy_free(checked);curl_global_cleanup();return result;
    }
    if(port<0 || metrics_port<0 || metrics_port==port) {
        fprintf(stderr,"invalid port\n");return 2;
    }
    if(max_host_connections<0) {
        fprintf(stderr,"invalid --max-host-connections (1..16)\n");return 2;
    }
    if(doh_connect_ms>doh_timeout_ms) {
        fprintf(stderr,"--doh-connect-ms must be no greater than --doh-timeout-ms\n");return 2;
    }
    if(backup_address && !backup.url) {
        fprintf(stderr,"--backup-bootstrap-address requires --backup-upstream\n");return 2;
    }
    if(primary_share_set && !backup.url) {
        fprintf(stderr,"--failover-primary-share requires --backup-upstream\n");return 2;
    }
    if(upstream_hedge_ms && (!backup.url || upstream_hedge_ms>=doh_timeout_ms)) {
        fprintf(stderr,"--upstream-hedge-ms requires --backup-upstream and a delay below --doh-timeout-ms\n");return 2;
    }
    if(!dnsp_service_active() && !dnsp_install_handlers(stop_now,request_report)) {
        fprintf(stderr,"level=error event=control_handler\n");return 1;
    }
#ifndef _WIN32
    struct sigaction reload_action={.sa_handler=request_reload,.sa_flags=SA_RESTART};
    sigemptyset(&reload_action.sa_mask);
    if(sigaction(SIGHUP,&reload_action,NULL)!=0) {fprintf(stderr,"cannot install reload handler\n");return 1;}
#endif
    if(!init_curl()) return 1;
    const curl_version_info_data *curl_info=curl_version_info(CURLVERSION_NOW);
    upstream_http_version=select_http_version(curl_info?curl_info->features:0,
                                              curl_info?curl_info->version_num:0,prefer_h3);
    if(upstream_http_version==CURL_HTTP_VERSION_NONE) {
        fprintf(stderr,"--upstream-http=prefer-h3 requires libcurl with HTTP/3 support and TCP fallback (7.88.0 or newer)\n");
        curl_global_cleanup();return 2;
    }
    if(!configure_upstreams(bootstrap_address,backup_address,prefer_h3)) {
        free_upstreams();
        curl_global_cleanup();return 2;
    }
    for(size_t i=0;i<MAX_CLIENTS;i++) clients[i].fd=DNSP_BAD_SOCKET;
    for(size_t i=0;i<MAX_METRICS_CLIENTS;i++) metric_clients[i].fd=DNSP_BAD_SOCKET;
    multi=curl_multi_init();
    if(!multi) {
        fprintf(stderr,"level=error event=curl_multi_init\n");
        free_upstreams();
        curl_global_cleanup();
        return 1;
    }
    dnsp_socket_t udp[MAX_LISTENERS],tcp[MAX_LISTENERS],mfd=DNSP_BAD_SOCKET;
    for(size_t i=0;i<MAX_LISTENERS;i++) udp[i]=tcp[i]=DNSP_BAD_SOCKET;
    int exitcode=1;
    PollItem *items=NULL;
    dnsp_pollfd *pfds=NULL;
    doh_headers=curl_slist_append(NULL,"Content-Type: application/dns-message");
    struct curl_slist *headers=doh_headers?curl_slist_append(doh_headers,"Accept: application/dns-message"):NULL;
    if(!headers) {
        fprintf(stderr,"level=error event=doh_headers_allocation\n");
        goto cleanup;
    }
    doh_headers=headers; /* Shared read-only until every easy handle is gone. */
    if(cache_entries && !(answer_cache=calloc(cache_entries,sizeof(*answer_cache)))) {
        fprintf(stderr,"level=error event=cache_allocation\n");
        goto cleanup;
    }
    if(policy_config.count) {
        char error[256];atomic_bool cancel=false;
        domain_policy=policy_load(&policy_config,&cancel,error);
        if(!domain_policy) {fprintf(stderr,"level=error event=blocklist_load message=%s\n",error);exitcode=2;goto cleanup;}
        domain_policy->generation=1;domain_policy->loaded_ms=dnsp_clock_ms(true);
        policy_next_check=clock_ms()+policy_reload_ms;
        fprintf(stderr,"level=info event=blocklist_load generation=1 deny=%zu allow=%zu bytes=%zu\n",
            domain_policy->deny.count,domain_policy->allow.count,domain_policy->bytes);
    }
#define MULTI_OPT(key,val) do { \
    CURLMcode code=curl_multi_setopt(multi,key,val); \
    if(code!=CURLM_OK) { \
        fprintf(stderr,"level=error event=curl_multi_setopt option=%s code=%d\n",#key,(int)code); \
        goto cleanup; \
    } \
} while(0)
    MULTI_OPT(CURLMOPT_MAX_TOTAL_CONNECTIONS,16L);
    MULTI_OPT(CURLMOPT_MAX_HOST_CONNECTIONS,(long)max_host_connections);
    bool https=!primary.loopback_http || (backup.url && !backup.loopback_http);
    MULTI_OPT(CURLMOPT_PIPELINING,https && upstream_http_version!=CURL_HTTP_VERSION_1_1?CURLPIPE_MULTIPLEX:CURLPIPE_NOTHING);
    MULTI_OPT(CURLMOPT_SOCKETFUNCTION,on_curl_socket);
    MULTI_OPT(CURLMOPT_TIMERFUNCTION,curl_timer_callback);
#undef MULTI_OPT
    for(size_t i=0;i<bind_count;i++) {
        udp[i]=listener("dns_udp",SOCK_DGRAM,bindips[i],port);
        if(udp[i]==DNSP_BAD_SOCKET) goto cleanup;
        tcp[i]=listener("dns_tcp",SOCK_STREAM,bindips[i],port);
        if(tcp[i]==DNSP_BAD_SOCKET) goto cleanup;
    }
    if(metrics_port) {
        mfd=listener("metrics",SOCK_STREAM,"127.0.0.1",metrics_port);
        if(mfd==DNSP_BAD_SOCKET) goto cleanup;
    }
    const size_t cap=2*bind_count+1+MAX_CLIENTS+MAX_METRICS_CLIENTS+MAX_CURL_SOCKETS;
    items=calloc(cap,sizeof(*items));
    pfds=calloc(cap,sizeof(*pfds));
    if(!items || !pfds) {
        fprintf(stderr,"level=error event=poll_allocation\n");
        goto cleanup;
    }
    const char *http_preference=prefer_h3?"h3":"http/1.1";
    if(!primary.loopback_http && upstream_http_version==CURL_HTTP_VERSION_2TLS) http_preference="h2";
    resolver_started_ms=clock_ms();
    for(size_t i=0;i<bind_count;i++) fprintf(stderr,"level=info event=listening address=%s port=%d metrics_port=%d upstream_scheme=%s"
            " http_preference=%s backup=%s libcurl_build=%s libcurl_runtime=%s\n",
            bindips[i],port,metrics_port,primary.loopback_http?"http":"https",http_preference,
            backup.url?"enabled":"disabled",LIBCURL_VERSION,curl_info?curl_info->version:"unknown");
    if(!dnsp_service_ready()) goto cleanup;
    exitcode=0;
    while(!stopping) {
        if(!dnsp_service_tick()) {exitcode=1;break;}
        uint64_t now=clock_ms();
        policy_tick(now);
        hedge_tick(now);
        if(atomic_load_explicit(&report_requested,memory_order_relaxed)) {
            atomic_store_explicit(&report_requested,false,memory_order_relaxed);
            for(size_t i=0;i<bind_count;i++)
                report_status(now-resolver_started_ms,bindips[i],port,metrics_port,http_preference,max_host_connections);
        }
        if(curl_deadline>=0 && (int64_t)now>=curl_deadline) {
            metrics.timer_fires++;
            if(!drive_curl(CURL_SOCKET_TIMEOUT,0)) {exitcode=1;break;}
        }
        if(upstream_hedge_ms) {expire_hedged_queries(clock_ms());now=clock_ms();}
        size_t n=0,tcp_count=0;
#define ADD(kind_,fd_,events_,idx_,gen_) do { \
    pfds[n]=(dnsp_pollfd){.fd=(fd_),.events=(events_)}; \
    items[n++]=(PollItem){.kind=(kind_),.idx=(idx_),.generation=(gen_)}; \
} while(0)
        for(size_t i=0;i<bind_count;i++) {
            ADD(P_UDP,udp[i],POLLIN,i,0);
            ADD(P_TCP_LISTEN,tcp[i],POLLIN,i,0);
        }
        if(mfd!=DNSP_BAD_SOCKET) ADD(P_METRIC_LISTEN,mfd,POLLIN,0,0);
        for(size_t i=0;i<MAX_CLIENTS;i++) if(clients[i].fd!=DNSP_BAD_SOCKET) {
            /* Even events=0 reports resets/errors while reads are paused. */
            ADD(P_TCP_CLIENT,clients[i].fd,tcp_events(&clients[i]),i,clients[i].generation);
            tcp_count++;
        }
        for(size_t i=0;i<MAX_METRICS_CLIENTS;i++) if(metric_clients[i].fd!=DNSP_BAD_SOCKET)
            ADD(P_METRIC_CLIENT,metric_clients[i].fd,metric_clients[i].reply_len?POLLOUT:POLLIN,i,metric_clients[i].generation);
        for(size_t i=0;i<curl_socket_count;i++) {
            short ev=0;
            if(curl_sockets[i].action&CURL_POLL_IN) ev|=POLLIN;
            if(curl_sockets[i].action&CURL_POLL_OUT) ev|=POLLOUT;
            ADD(P_CURL,curl_sockets[i].fd,ev,0,curl_sockets[i].generation);
        }
#undef ADD
        int timeout=1000; /* signals and client idle expiry */
        if(policy_worker.running) timeout=25;
        else if(domain_policy && policy_reload_ms) {
            uint64_t left=now>=policy_next_check?0:policy_next_check-now;
            if(left<(uint64_t)timeout) timeout=(int)left;
        }
        if(curl_deadline>=0) {
            int64_t left=curl_deadline-(int64_t)now;
            if(left<0) left=0;
            if(left<timeout) timeout=(int)left;
        }
        if(upstream_hedge_ms) for(Query *q=active;q;q=q->next) {
            uint64_t deadlines[]={q->hedge_at_ms,q->failover_deadline_ms};
            for(size_t i=0;i<sizeof(deadlines)/sizeof(deadlines[0]);i++) if(deadlines[i]) {
                uint64_t left=now>=deadlines[i]?0:deadlines[i]-now;
                if(left<(uint64_t)timeout) timeout=(int)left;
            }
        }
        uint64_t idle_ms=tcp_idle_ms;
        if(tcp_count>=TCP_PRESSURE_CLIENTS && idle_ms>TCP_PRESSURE_IDLE_MS) idle_ms=TCP_PRESSURE_IDLE_MS;
        for(size_t i=0;i<MAX_CLIENTS;i++) if(clients[i].fd!=DNSP_BAD_SOCKET) {
            uint64_t deadline=tcp_deadline(&clients[i],idle_ms);
            if(!deadline) continue;
            uint64_t left=now>=deadline?0:deadline-now;
            if(left<(uint64_t)timeout) timeout=(int)left;
        }
        int result=dnsp_poll(pfds,n,timeout);
        if(result<0 && !dnsp_socket_retry()) {
            fprintf(stderr,"level=error event=poll message=%s\n",dnsp_socket_message(dnsp_socket_error()));
            exitcode=1;break;
        }
        expire_clients(clock_ms(),idle_ms);
        for(size_t i=0;i<n && result>0;i++) {
            short re=pfds[i].revents;
            if(!re) continue;
            result--;
            dnsp_socket_t fd=pfds[i].fd;
            switch(items[i].kind) {
                case P_UDP:if(re&POLLIN) udp_io(fd);break;
                case P_TCP_LISTEN:if(re&POLLIN) accept_tcp(fd,false);break;
                case P_METRIC_LISTEN:if(re&POLLIN) accept_tcp(mfd,true);break;
                case P_TCP_CLIENT: {
                    Client *c=&clients[items[i].idx];
                    if(c->fd!=fd || c->generation!=items[i].generation) break;
                    if(re&(POLLERR|POLLNVAL|POLLHUP)) close_client(c);
                    else tcp_io(c,re); /* Peer SHUT_WR arrives as readable EOF. */
                    break;
                }
                case P_METRIC_CLIENT: {
                    MetricClient *c=&metric_clients[items[i].idx];
                    if(c->fd!=fd || c->generation!=items[i].generation) break;
                    if(re&(POLLERR|POLLHUP|POLLNVAL)) close_metric(c);
                    else metric_io(c,re);
                    break;
                }
                case P_CURL:
                    if(curl_socket_still_watched(fd,items[i].generation)) {
                        int ev=0;
                        if(re&POLLIN) ev|=CURL_CSELECT_IN;
                        if(re&POLLOUT) ev|=CURL_CSELECT_OUT;
                        if(re&(POLLERR|POLLHUP|POLLNVAL)) ev|=CURL_CSELECT_ERR;
                        if(!drive_curl(fd,ev)) {exitcode=1;stopping=1;}
                    }
                    break;
            }
            if(stopping) break;
        }
    }
cleanup:
    if(policy_worker.running) {
        atomic_store_explicit(&policy_worker.cancel,true,memory_order_relaxed);
        policy_worker_join(&policy_worker);
    }
    policy_free(policy_worker.candidate);policy_worker.candidate=NULL;
    policy_free(domain_policy);domain_policy=NULL;
    free(items);free(pfds);
    for(size_t i=0;i<MAX_CLIENTS;i++) close_client(&clients[i]);
    for(size_t i=0;i<MAX_METRICS_CLIENTS;i++) close_metric(&metric_clients[i]);
    while(active) remove_query(active);
    while(idle_easy_count) curl_easy_cleanup(idle_easies[--idle_easy_count]);
    free(answer_cache);
    for(size_t i=0;i<bind_count;i++) {
        if(udp[i]!=DNSP_BAD_SOCKET) dnsp_close(udp[i]);
        if(tcp[i]!=DNSP_BAD_SOCKET) dnsp_close(tcp[i]);
    }
    if(mfd!=DNSP_BAD_SOCKET) dnsp_close(mfd);
    curl_multi_cleanup(multi);
    curl_slist_free_all(doh_headers);
    free_upstreams();
    curl_global_cleanup();
    return exitcode;
}

#ifdef _WIN32
int wmain(int argc,wchar_t **wide) {
    char **argv=calloc((size_t)argc+1,sizeof(*argv));
    if(!argv) return 1;
    int result=1;
    for(int i=0;i<argc;i++) {
        int size=WideCharToMultiByte(CP_UTF8,WC_ERR_INVALID_CHARS,wide[i],-1,NULL,0,NULL,NULL);
        if(!size || !(argv[i]=malloc((size_t)size)) ||
           !WideCharToMultiByte(CP_UTF8,WC_ERR_INVALID_CHARS,wide[i],-1,argv[i],size,NULL,NULL)) goto done;
    }
    dnsp_service_reload=request_reload;
    result=argc>1 && !strcmp(argv[1],"--service") ? dnsp_service_dispatch(argc,argv,dnsp_run,stop_now) : dnsp_run(argc,argv);
done:
    for(int i=0;i<argc;i++) free(argv[i]);
    free(argv);return result;
}
#else
int main(int argc,char **argv) {return dnsp_run(argc,argv);}
#endif
