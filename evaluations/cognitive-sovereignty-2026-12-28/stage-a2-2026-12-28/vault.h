#ifndef SI_CS_VAULT_H
#define SI_CS_VAULT_H
#include <stddef.h>
#include <stdint.h>
#define MAX_ENVELOPE 156
#define MAX_PLAINTEXT 128
typedef struct {
    unsigned char bytes[MAX_ENVELOPE];
    size_t len;
} VaultObject;
int vault_bind(const VaultObject *obj,const uint32_t commitment[8]);
int vault_open(const VaultObject *object,uint32_t object_id,unsigned char out[MAX_PLAINTEXT],size_t *size);
int vault_digest(const unsigned char *data,size_t size,unsigned char digest[32]);
#endif
