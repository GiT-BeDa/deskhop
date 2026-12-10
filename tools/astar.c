/* A*-Kern für tools/router.py: zwei Lagen, 8 Nachbarn + Lagenwechsel (Via).
 * Kosten ganzzahlig: gerade 10, diagonal 14, Via via_cost, Lage 1 mit Faktor pen1/10.
 * Rückgabe: Pfadlänge (Zellen) oder -1. Pfad als (lage, i, j)-Tripel in out (max out_max).
 * Übersetzen: gcc -O2 -shared -fPIC -o astar.so astar.c
 */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

typedef struct { int32_t f; int32_t idx; } node_t;

static node_t *heap; static int hn, hcap;

static void hpush(int32_t f, int32_t idx) {
    if (hn == hcap) { hcap = hcap ? hcap * 2 : 1 << 16; heap = realloc(heap, sizeof(node_t) * hcap); }
    int i = hn++;
    while (i > 0) { int p = (i - 1) / 2; if (heap[p].f <= f) break; heap[i] = heap[p]; i = p; }
    heap[i].f = f; heap[i].idx = idx;
}
static node_t hpop(void) {
    node_t top = heap[0]; node_t last = heap[--hn]; int i = 0;
    for (;;) { int c = 2 * i + 1; if (c >= hn) break; if (c + 1 < hn && heap[c + 1].f < heap[c].f) c++; if (heap[c].f >= last.f) break; heap[i] = heap[c]; i = c; }
    heap[i] = last; return top;
}

static inline int32_t octile(int di, int dj) {
    if (di < 0) di = -di;
    if (dj < 0) dj = -dj;
    int mn = di < dj ? di : dj, mx = di < dj ? dj : di;
    return 10 * mx + 4 * mn;
}

int astar(int ny, int nx,
          const uint8_t *blocked,   /* 2*ny*nx */
          const uint8_t *via_block, /* ny*nx */
          const uint8_t *tree,      /* 2*ny*nx, Zielzellen */
          const int32_t *src, int nsrc, /* (l,i,j)*nsrc */
          int gi, int gj, int via_cost, int pen1, long max_exp,
          int32_t *out, int out_max)
{
    long N = (long)ny * nx;
    int32_t *dist = malloc(sizeof(int32_t) * 2 * N);
    int32_t *prev = malloc(sizeof(int32_t) * 2 * N);
    uint8_t *closed = calloc(2 * N, 1);
    for (long k = 0; k < 2 * N; k++) dist[k] = INT32_MAX;
    hn = 0;
    for (int s = 0; s < nsrc; s++) {
        int l = src[3 * s], i = src[3 * s + 1], j = src[3 * s + 2];
        long id = l * N + (long)i * nx + j;
        if (blocked[id] && !tree[id]) continue;
        dist[id] = 0; prev[id] = -1; hpush(octile(i - gi, j - gj), (int32_t)id);
    }
    if (hn == 0) for (int s = 0; s < nsrc; s++) {
        int l = src[3 * s], i = src[3 * s + 1], j = src[3 * s + 2];
        long id = l * N + (long)i * nx + j;
        dist[id] = 0; prev[id] = -1; hpush(octile(i - gi, j - gj), (int32_t)id);
    }
    static const int DI[8] = {-1, 1, 0, 0, -1, -1, 1, 1}, DJ[8] = {0, 0, -1, 1, -1, 1, -1, 1}, C[8] = {10, 10, 10, 10, 14, 14, 14, 14};
    long exp = 0; int32_t found = -1;
    while (hn) {
        node_t nd = hpop(); int32_t id = nd.idx;
        if (closed[id]) continue;
        closed[id] = 1;
        int l = id / N; long r = id % N; int i = r / nx, j = r % nx;
        if (tree[id] && dist[id] > 0) { found = id; break; }
        if (++exp > max_exp) break;
        int32_t d = dist[id];
        const uint8_t *bl = blocked + l * N;
        for (int k = 0; k < 8; k++) {
            int a = i + DI[k], b = j + DJ[k];
            if (a < 0 || b < 0 || a >= ny || b >= nx) continue;
            long t = l * N + (long)a * nx + b;
            if (bl[(long)a * nx + b] && !tree[t]) continue;
            if (k >= 4 && bl[(long)i * nx + b] && bl[(long)a * nx + j]) continue;
            int32_t c = l ? (C[k] * pen1) / 10 : C[k];
            int32_t ndist = d + c;
            if (ndist < dist[t]) { dist[t] = ndist; prev[t] = id; hpush(ndist + octile(a - gi, b - gj), (int32_t)t); }
        }
        if (!via_block[r]) {
            int o = 1 - l; long t = o * N + r;
            if (!blocked[t] || tree[t]) {
                int32_t ndist = d + via_cost;
                if (ndist < dist[t]) { dist[t] = ndist; prev[t] = id; hpush(ndist + octile(i - gi, j - gj), (int32_t)t); }
            }
        }
    }
    int len = -1;
    if (found >= 0) {
        len = 0; int32_t id = found;
        while (id >= 0 && len < out_max) {
            int l = id / N; long r = id % N;
            out[3 * len] = l; out[3 * len + 1] = r / nx; out[3 * len + 2] = r % nx; len++;
            id = prev[id];
        }
        /* umdrehen: Start zuerst */
        for (int a = 0, b = len - 1; a < b; a++, b--)
            for (int q = 0; q < 3; q++) { int32_t tmp = out[3 * a + q]; out[3 * a + q] = out[3 * b + q]; out[3 * b + q] = tmp; }
    }
    free(dist); free(prev); free(closed);
    return len;
}

/* Variante mit Kostenkarte (PathFinder): cost[2*N] (10 = Grundkosten), vcost[N] Kosten eines Vias an der Zelle.
 * blocked[] bleibt harte Sperre (Pads fremder Netze, Rand, Trennstreifen). */
int astar_cost(int ny, int nx,
               const uint8_t *blocked, const uint8_t *via_block, const uint8_t *tree,
               const uint16_t *cost, const uint16_t *vcost,
               const int32_t *src, int nsrc, int gi, int gj, long max_exp,
               int32_t *out, int out_max)
{
    long N = (long)ny * nx;
    int32_t *dist = malloc(sizeof(int32_t) * 2 * N);
    int32_t *prev = malloc(sizeof(int32_t) * 2 * N);
    uint8_t *closed = calloc(2 * N, 1);
    for (long k = 0; k < 2 * N; k++) dist[k] = INT32_MAX;
    hn = 0;
    for (int s = 0; s < nsrc; s++) {
        int l = src[3 * s], i = src[3 * s + 1], j = src[3 * s + 2];
        long id = l * N + (long)i * nx + j;
        dist[id] = 0; prev[id] = -1; hpush(octile(i - gi, j - gj), (int32_t)id);
    }
    static const int DI[8] = {-1, 1, 0, 0, -1, -1, 1, 1}, DJ[8] = {0, 0, -1, 1, -1, 1, -1, 1}, C[8] = {10, 10, 10, 10, 14, 14, 14, 14};
    long exp = 0; int32_t found = -1;
    while (hn) {
        node_t nd = hpop(); int32_t id = nd.idx;
        if (closed[id]) continue;
        closed[id] = 1;
        int l = id / N; long r = id % N; int i = r / nx, j = r % nx;
        if (tree[id] && dist[id] > 0) { found = id; break; }
        if (++exp > max_exp) break;
        int32_t d = dist[id];
        const uint8_t *bl = blocked + l * N;
        for (int k = 0; k < 8; k++) {
            int a = i + DI[k], b = j + DJ[k];
            if (a < 0 || b < 0 || a >= ny || b >= nx) continue;
            long rr = (long)a * nx + b, t = l * N + rr;
            if (bl[rr] && !tree[t]) continue;
            if (k >= 4 && bl[(long)i * nx + b] && bl[(long)a * nx + j]) continue;
            int32_t c = (C[k] * (int32_t)cost[t]) / 10;
            int32_t ndist = d + c;
            if (ndist < dist[t]) { dist[t] = ndist; prev[t] = id; hpush(ndist + octile(a - gi, b - gj), (int32_t)t); }
        }
        if (!via_block[r]) {
            int o = 1 - l; long t = o * N + r;
            if (!blocked[t] || tree[t]) {
                int32_t ndist = d + vcost[r];
                if (ndist < dist[t]) { dist[t] = ndist; prev[t] = id; hpush(ndist + octile(i - gi, j - gj), (int32_t)t); }
            }
        }
    }
    int len = -1;
    if (found >= 0) {
        len = 0; int32_t id = found;
        while (id >= 0 && len < out_max) {
            int l = id / N; long r = id % N;
            out[3 * len] = l; out[3 * len + 1] = r / nx; out[3 * len + 2] = r % nx; len++;
            id = prev[id];
        }
        for (int a = 0, b = len - 1; a < b; a++, b--)
            for (int q = 0; q < 3; q++) { int32_t tmp = out[3 * a + q]; out[3 * a + q] = out[3 * b + q]; out[3 * b + q] = tmp; }
    }
    free(dist); free(prev); free(closed);
    return len;
}
