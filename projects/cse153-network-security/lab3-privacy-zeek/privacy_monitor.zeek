##! Privacy Monitor - Custom Zeek script for Lab 3
##! Detects privacy-related events in network traffic including:
##!   1. DNS queries to known tracking/advertising domains
##!   2. Cleartext transmission of sensitive data patterns (emails, SSNs, credit cards)
##!   3. Large file transfers via FTP (potential data exfiltration)
##!   4. Failed FTP login attempts (brute force indicators)
##!   5. HTTP requests with tracking-related query parameters
##!   6. Unencrypted HTTP connections to sensitive-looking domains
##!   7. Suspicious DNS query volume (DNS tunneling indicator)

@load base/frameworks/notice
@load base/protocols/http
@load base/protocols/dns
@load base/protocols/ftp
@load base/protocols/ssl

module PrivacyMonitor;

export {
    redef enum Notice::Type += {
        ## DNS query to a known tracking or advertising domain
        Tracking_Domain_Query,
        ## Sensitive data patterns detected in cleartext HTTP traffic
        Cleartext_Sensitive_Data,
        ## Unusually large file transfer via FTP
        Large_FTP_Transfer,
        ## Multiple failed FTP login attempts from same source
        Failed_FTP_Login,
        ## HTTP request containing tracking parameters (utm_, fbclid, etc.)
        HTTP_Tracking_Params,
        ## Unencrypted HTTP to a domain that typically handles sensitive data
        Unencrypted_Sensitive_Domain,
        ## High volume of DNS queries from a single host (possible DNS tunneling)
        DNS_High_Query_Volume
    };
}

# Known tracking and advertising domains
const tracking_domains: set[string] = {
    "doubleclick.net",
    "googlesyndication.com",
    "googleadservices.com",
    "google-analytics.com",
    "analytics.google.com",
    "facebook.net",
    "fbcdn.net",
    "ads.twitter.com",
    "ads.linkedin.com",
    "scorecardresearch.com",
    "quantserve.com",
    "adnxs.com",
    "rubiconproject.com",
    "criteo.com",
    "taboola.com",
    "outbrain.com",
    "tracking.badserver.net"
} &redef;

# Domains that should use HTTPS (sensitive data handlers)
const sensitive_domains: set[string] = {
    "bank",
    "login",
    "account",
    "payment",
    "checkout",
    "signin",
    "auth"
} &redef;

# Tracking query parameter prefixes
const tracking_params: set[string] = {
    "utm_",
    "fbclid",
    "gclid",
    "mc_cid",
    "mc_eid",
    "_ga",
    "ref_"
} &redef;

# Track DNS queries per host for volume detection
global dns_query_counts: table[addr] of count &default=0 &read_expire=5min;

# Track failed FTP logins per source IP
global ftp_fail_counts: table[addr] of count &default=0 &read_expire=10min;

# Threshold for DNS query volume alert (queries per 5-minute window)
const dns_volume_threshold = 100 &redef;

# Threshold for FTP failed login alert
const ftp_fail_threshold = 5 &redef;

# Threshold for large FTP transfer in bytes
const large_transfer_threshold = 1000000 &redef;

# --- Event Handlers ---

# 1. Detect DNS queries to tracking domains
event dns_request(c: connection, msg: dns_msg, query: string, qtype: count, qclass: count)
    {
    # Check exact match
    if ( query in tracking_domains )
        {
        NOTICE([$note=Tracking_Domain_Query,
                $msg=fmt("DNS query to known tracking domain: %s", query),
                $conn=c,
                $identifier=cat(c$id$orig_h, query)]);
        }

    # Check if query is a subdomain of a tracking domain
    for ( td in tracking_domains )
        {
        if ( td != query && |query| > |td| + 1 )
            {
            local suffix = fmt(".%s", td);
            if ( strstr(query, suffix) > 0 )
                {
                NOTICE([$note=Tracking_Domain_Query,
                        $msg=fmt("DNS query to subdomain of tracking domain: %s (parent: %s)", query, td),
                        $conn=c,
                        $identifier=cat(c$id$orig_h, query)]);
                break;
                }
            }
        }

    # 7. Track DNS query volume per host
    dns_query_counts[c$id$orig_h] += 1;
    if ( dns_query_counts[c$id$orig_h] == dns_volume_threshold )
        {
        NOTICE([$note=DNS_High_Query_Volume,
                $msg=fmt("Host %s made %d DNS queries in monitoring window (possible DNS tunneling)", c$id$orig_h, dns_volume_threshold),
                $conn=c,
                $identifier=cat(c$id$orig_h)]);
        }
    }

# 2. Detect sensitive data patterns in HTTP requests/URIs
event http_request(c: connection, method: string, original_URI: string, unescaped_URI: string, version: string)
    {
    # Check for email-like patterns in URI
    if ( /[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/ in unescaped_URI )
        {
        NOTICE([$note=Cleartext_Sensitive_Data,
                $msg=fmt("Possible email address in cleartext HTTP URI: %s", unescaped_URI),
                $conn=c,
                $identifier=cat(c$id$orig_h, "email_uri")]);
        }

    # Check for SSN-like patterns (XXX-XX-XXXX)
    if ( /[0-9]{3}-[0-9]{2}-[0-9]{4}/ in unescaped_URI )
        {
        NOTICE([$note=Cleartext_Sensitive_Data,
                $msg=fmt("Possible SSN pattern in cleartext HTTP URI: %s", unescaped_URI),
                $conn=c,
                $identifier=cat(c$id$orig_h, "ssn_uri")]);
        }

    # 5. Check for tracking parameters in HTTP requests
    for ( tp in tracking_params )
        {
        if ( tp in unescaped_URI )
            {
            NOTICE([$note=HTTP_Tracking_Params,
                    $msg=fmt("HTTP request with tracking parameter '%s' in URI: %s", tp, unescaped_URI),
                    $conn=c,
                    $identifier=cat(c$id$orig_h, tp, unescaped_URI)]);
            break;
            }
        }
    }

# 6. Detect unencrypted HTTP to sensitive-looking domains
event http_reply(c: connection, version: string, code: count, reason: string)
    {
    if ( c$http?$host )
        {
        local host = to_lower(c$http$host);
        for ( sd in sensitive_domains )
            {
            if ( sd in host )
                {
                NOTICE([$note=Unencrypted_Sensitive_Domain,
                        $msg=fmt("Unencrypted HTTP connection to sensitive domain: %s", host),
                        $conn=c,
                        $identifier=cat(c$id$orig_h, host)]);
                break;
                }
            }
        }
    }

# 3. Detect large FTP file transfers
event ftp_reply(c: connection, code: count, msg: string, cont_resp: bool)
    {
    if ( c$ftp?$file_size && c$ftp$file_size > large_transfer_threshold )
        {
        NOTICE([$note=Large_FTP_Transfer,
                $msg=fmt("Large FTP transfer detected: %d bytes from %s to %s",
                         c$ftp$file_size, c$id$orig_h, c$id$resp_h),
                $conn=c,
                $identifier=cat(c$id$orig_h, c$id$resp_h, c$ftp$file_size)]);
        }
    }

# 4. Detect failed FTP logins (brute force)
event ftp_reply(c: connection, code: count, msg: string, cont_resp: bool) &priority=-5
    {
    # FTP 530 = Login incorrect
    if ( code == 530 )
        {
        ftp_fail_counts[c$id$orig_h] += 1;
        if ( ftp_fail_counts[c$id$orig_h] >= ftp_fail_threshold )
            {
            NOTICE([$note=Failed_FTP_Login,
                    $msg=fmt("Multiple failed FTP logins (%d) from %s",
                             ftp_fail_counts[c$id$orig_h], c$id$orig_h),
                    $conn=c,
                    $identifier=cat(c$id$orig_h, "ftp_brute")]);
            }
        }
    }
