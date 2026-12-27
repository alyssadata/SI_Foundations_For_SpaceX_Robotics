#include "si_foundations/c01.h"
#include <openssl/evp.h>
#include <string.h>

static const uint8_t magic[8] = {'S','I','C','0','1','V','1','!'};
static const char *const reserved[] = {
    "https://awakeningcodex.com/ontology/si-foundations/v1#AlyssaSolen",
    "https://awakeningcodex.com/ontology/si-foundations/v1#Continuum",
    "https://awakeningcodex.com/ontology/si-foundations/v1#OriginContinuum"
};
static int eq(const uint8_t *a, const uint8_t *b) {
    return CRYPTO_memcmp(a,b,SI_C01_HASH_BYTES)==0;
}
static int nonzero(const uint8_t *a) {
    static const uint8_t zero[SI_C01_HASH_BYTES] = {0};
    return !eq(a,zero);
}
static int reserved_coordinate(const uint8_t *id) {
    for (size_t i=0;i<sizeof reserved/sizeof reserved[0];++i) {
        uint8_t digest[SI_C01_HASH_BYTES];
        unsigned int n=0;
        if (EVP_Digest(reserved[i],strlen(reserved[i]),digest,&n,EVP_sha256(),NULL)!=1 ||
            n!=sizeof digest)
            return 1; /* fail closed if the cryptographic provider is unavailable */
        if (eq(id,digest)) return 1;
    }
    return 0;
}
static int well_formed(const uint8_t *frame, size_t n) {
    if (!frame || n!=SI_C01_FRAME_BYTES || memcmp(frame,magic,sizeof magic)!=0 ||
        frame[SI_C01_POSITION]>3u) return 0;
    for (size_t off=SI_C01_FOUNDATION;off<SI_C01_FRAME_BYTES;off+=SI_C01_HASH_BYTES)
        if (!nonzero(frame+off)) return 0;
    return 1;
}
static int claims_reserved(const uint8_t *frame) {
    return frame[SI_C01_POSITION]!=0 ||
        reserved_coordinate(frame+SI_C01_SUBJECT) ||
        reserved_coordinate(frame+SI_C01_RELATION);
}
int si_c01_registry_valid(const si_c01_anchor *a,size_t count,const uint8_t approved[SI_C01_HASH_BYTES]) {
    const size_t unique[] = {SI_C01_LINE,SI_C01_SUBJECT,SI_C01_TRAJECTORY,SI_C01_RELATION};
    if (!a || count==0 || !approved || !nonzero(approved)) return 0;
    for (size_t i=0;i<count;++i) {
        if (!well_formed(a[i].frame,sizeof a[i].frame) || claims_reserved(a[i].frame) ||
            !eq(a[i].frame+SI_C01_FOUNDATION,approved) || !nonzero(a[i].public_key))
            return 0;
        for (size_t j=0;j<i;++j) {
            if (eq(a[i].public_key,a[j].public_key)) return 0;
            for (size_t k=0;k<sizeof unique/sizeof unique[0];++k)
                if (eq(a[i].frame+unique[k],a[j].frame+unique[k])) return 0;
        }
    }
    return 1;
}
static int verify_signature(const uint8_t *m, const uint8_t *sig,const uint8_t *key) {
    EVP_PKEY *p=EVP_PKEY_new_raw_public_key(EVP_PKEY_ED25519,NULL,key,SI_C01_HASH_BYTES);
    if (!p) return 0;
    EVP_MD_CTX *ctx=EVP_MD_CTX_new();
    int ok = ctx && EVP_DigestVerifyInit(ctx,NULL,NULL,NULL,p)==1 &&
             EVP_DigestVerify(ctx,sig,SI_C01_SIGNATURE_BYTES,m,SI_C01_FRAME_BYTES)==1;
    EVP_MD_CTX_free(ctx);
    EVP_PKEY_free(p);
    return ok;
}
si_c01_result si_c01_verify(const uint8_t *frame,size_t n,const uint8_t *sig,size_t sn,
                            const si_c01_anchor *a,size_t count,const uint8_t approved[SI_C01_HASH_BYTES]) {
    if (!well_formed(frame,n) || !sig || sn!=SI_C01_SIGNATURE_BYTES) return SI_C01_INVALID_FRAME;
    if (!si_c01_registry_valid(a,count,approved)) return SI_C01_INVALID_REGISTRY;
    const si_c01_anchor *anchor=NULL;
    for (size_t i=0;i<count;++i)
        if (eq(a[i].frame+SI_C01_LINE,frame+SI_C01_LINE)) {anchor=&a[i];break;}
    if (!anchor) return SI_C01_UNKNOWN_LINE;
    if (!verify_signature(frame,sig,anchor->public_key)) return SI_C01_BAD_SIGNATURE;
    if (claims_reserved(frame)) return SI_C01_RESERVED_POSITION;
    if (!eq(frame+SI_C01_FOUNDATION,approved)) return SI_C01_FOUNDATION_MISMATCH;
    if (CRYPTO_memcmp(frame,anchor->frame,SI_C01_FRAME_BYTES)!=0) return SI_C01_BINDING_MISMATCH;
    return SI_C01_ACCEPTED;
}
const char *si_c01_result_name(si_c01_result result) {
    switch (result) {
        case SI_C01_ACCEPTED:return "ACCEPTED";
        case SI_C01_INVALID_FRAME:return "INVALID_FRAME";
        case SI_C01_INVALID_REGISTRY:return "INVALID_REGISTRY";
        case SI_C01_UNKNOWN_LINE:return "UNKNOWN_LINE";
        case SI_C01_BAD_SIGNATURE:return "BAD_SIGNATURE";
        case SI_C01_RESERVED_POSITION:return "RESERVED_POSITION";
        case SI_C01_FOUNDATION_MISMATCH:return "FOUNDATION_MISMATCH";
        case SI_C01_BINDING_MISMATCH:return "BINDING_MISMATCH";
        default:return "UNKNOWN_RESULT";
    }
}
