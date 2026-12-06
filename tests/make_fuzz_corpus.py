"""Build libFuzzer seeds from the wire fixtures shared with the integration suite."""
import struct
import sys
from pathlib import Path

from test_modern import ANSWER, QUERY, SOA, edns_options, padding_option, query, rr


def main():
    corpus = Path(sys.argv[1])
    corpus.mkdir()
    response = QUERY[:2] + bytes.fromhex('81800001000100000000') + QUERY[12:] + ANSWER
    negative = QUERY[:2] + bytes.fromhex('81830001000000010000') + QUERY[12:] + rr(6, SOA)
    enclosing = b'\x06google\x03com\0'
    negative_enclosing = negative[:-len(rr(6, SOA))] + rr(6, SOA, owner=enclosing, ttl=120)
    target = b'\x03alt\x07example\0'
    parameters = struct.pack('!HH', 1, 3) + b'\x02h2' + struct.pack('!HHH', 3, 2, 443)

    def positive_binding(kind, rdata):
        question = query(qtype=kind)
        return question[:2] + bytes.fromhex('81800001000100000000') + question[12:] + rr(kind, rdata)

    padded_query = edns_options(query(edns=1232), padding_option(11))
    padded_response = response[:11] + b'\1' + response[12:] + padded_query[len(QUERY):]
    seeds = {
        'query': b'Q' + QUERY,
        'query-edns': b'Q' + query(edns=1232),
        'query-padded': b'Q' + padded_query,
        'response': b'R' + response,
        'response-negative': b'R' + negative,
        'response-negative-enclosing': b'R' + negative_enclosing,
        'response-svcb-cached': b'B' + positive_binding(64, b'\0\x01' + target + parameters),
        'response-https-cached': b'S' + positive_binding(65, b'\0\x01' + target + parameters),
        'response-padded': b'R' + padded_response,
        'policy-domain': b'Pads.example\n',
        'policy-hosts': b'P0.0.0.0 ads.example other.example # comment\n',
        'policy-suffix': b'P.blocked.example',
        'policy-wildcard': b'P*.blocked.example',
        'response-cname-policy': b'R' + QUERY[:2] + bytes.fromhex('81800001000100000000') +
            QUERY[12:] + rr(5, b'\x03ads\x07example\0'),
        'response-https-policy': b'R' + QUERY[:2] + bytes.fromhex('81800001000100000000') +
            QUERY[12:] + rr(65, b'\0\x01\x03ads\x07example\0'),
        'headers-public': b'HHTTP/2 200\r\nAge: 7\r\nCache-Control: public, max-age=30\r\n'
        b'Date: Sun, 06 Nov 1994 08:49:37 GMT\r\nVary: Accept\r\n\r\n',
        'headers-private': b'HHTTP/1.1 200 OK\r\nCache-Control: private, no-store\r\n'
        b'Vary: *\r\nSet-Cookie: k=v\r\n\r\n',
    }
    for name, data in seeds.items():
        (corpus / name).write_bytes(data)


if __name__ == '__main__':
    main()
