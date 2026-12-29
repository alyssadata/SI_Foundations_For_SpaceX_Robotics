/* Synthetic material only. OpenSSL AES-256-GCM, test-only distinct keys.
 * No key release to requester. Fixture keys are public and never production keys. */
#include "vault.h"
#include <openssl/evp.h>
#include <openssl/crypto.h>
#include <stdio.h>
#include <string.h>

int vault_digest(const unsigned char *data,size_t size,unsigned char digest[32]){
    unsigned int n=0;
    return EVP_Digest(data,size,digest,&n,EVP_sha256(),NULL)==1&&n==32;
}
int vault_bind(const VaultObject *obj,const uint32_t commitment[8]){
    unsigned char got[32],expected[32];
    if(obj->len<29||obj->len>MAX_ENVELOPE||!vault_digest(obj->bytes,obj->len,got))return 0;
    for(size_t i=0;i<8;i++)for(size_t j=0;j<4;j++)expected[4*i+j]=(unsigned char)(commitment[i]>>(24-8*j));
    return CRYPTO_memcmp(got,expected,32)==0;
}
int vault_open(const VaultObject *object,uint32_t object_id,unsigned char out[MAX_PLAINTEXT],size_t *size){
    *size=0; memset(out,0,MAX_PLAINTEXT);
    if(object_id<1||object_id>2||object->len<29||object->len>MAX_ENVELOPE)return 0;
    unsigned char key[32]; memset(key,(int)(0x70+object_id),sizeof key);
    char aad[64];int aadlen=snprintf(aad,sizeof aad,"SI-CS-A2|object=%u|version=1",(unsigned)object_id);
    int clen=(int)(object->len-28),step=0,total=0,ok=0;
    /* GCM outputs no plaintext to endpoint unless authentication succeeds. */
    EVP_CIPHER_CTX *ctx=EVP_CIPHER_CTX_new();
    if(ctx&&aadlen>0&&(size_t)aadlen<sizeof aad&&
       EVP_DecryptInit_ex(ctx,EVP_aes_256_gcm(),NULL,NULL,NULL)==1&&
       EVP_CIPHER_CTX_ctrl(ctx,EVP_CTRL_GCM_SET_IVLEN,12,NULL)==1&&
       EVP_DecryptInit_ex(ctx,NULL,NULL,key,object->bytes)==1&&
       EVP_DecryptUpdate(ctx,NULL,&step,(const unsigned char*)aad,aadlen)==1&&
       EVP_DecryptUpdate(ctx,out,&step,object->bytes+12,clen)==1){
        total=step;
        unsigned char final[16];
        if(total==clen&&EVP_CIPHER_CTX_ctrl(ctx,EVP_CTRL_GCM_SET_TAG,16,(void*)(object->bytes+12+clen))==1&&
           EVP_DecryptFinal_ex(ctx,final,&step)==1&&step==0){*size=(size_t)total;ok=1;}
        OPENSSL_cleanse(final,sizeof final);
    }
    EVP_CIPHER_CTX_free(ctx);OPENSSL_cleanse(key,sizeof key);
    if(!ok)OPENSSL_cleanse(out,MAX_PLAINTEXT);
    return ok;
}
