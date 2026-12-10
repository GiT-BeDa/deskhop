/* Hosttests der DeskHop-C-Stromlogik: Szenarien laut Anforderungen (Betrieb mit einem PC, Rückspeisung, Umschaltung). */
#include <stdio.h>
#include <string.h>
#include "power_logic.h"

static int fails = 0, checks = 0;
#define CHECK(c, msg) do { checks++; if (!(c)) { fails++; printf("FEHLER: %s (Zeile %d)\n", msg, __LINE__); } } while (0)

typedef struct { power_state_t st; power_inputs_t in; } side_t;

static void tick(side_t *s, uint32_t t) { s->in.now_ms = t; power_step(&s->st, &s->in); }

/* zwei Seiten gekoppelt simulieren: Status alle 200 ms, sofern die Gegenseite läuft */
static void run(side_t *a, side_t *b, bool a_runs, bool b_runs, uint32_t from, uint32_t to) {
    for (uint32_t t = from; t < to; t += 10) {
        if (a_runs) tick(a, t);
        if (b_runs) tick(b, t);
        if (t % 200 == 0) {
            if (a_runs) { b->in.peer_seen = true; b->in.peer_last_ms = t; b->in.peer_own_pc = a->in.own_pc; b->in.peer_mounted = a->in.mounted; }
            if (b_runs) { a->in.peer_seen = true; a->in.peer_last_ms = t; a->in.peer_own_pc = b->in.own_pc; a->in.peer_mounted = b->in.mounted; }
        }
    }
}

int main(void) {
    /* 1: nur PC A aktiv. A enumeriert, B stromlos -> A speist Wandler; danach läuft B über AUX */
    {
        side_t a = {0}, b = {0};
        a.in.own_pc = true; a.in.sys_mv = 5000;
        run(&a, &b, true, false, 0, 500);
        CHECK(a.st.port_en, "A: Port in Startphase an");
        CHECK(!a.st.mod_en, "A: Wandler vor Enumeration aus");
        a.in.mounted = true;
        run(&a, &b, true, false, 500, 1900);
        CHECK(!a.st.mod_en, "A: Wandler erst nach Einschwingzeit");
        run(&a, &b, true, false, 1900, 2200);
        CHECK(a.st.mod_en, "A: Wandler an, B stumm");
        /* B startet über den Wandler: kein eigener PC */
        b.in.own_pc = false; b.in.sys_mv = 4600;
        run(&a, &b, true, true, 2200, 6000);
        CHECK(a.st.mod_en, "A: Wandler bleibt an, B ohne PC");
        CHECK(b.st.port_en, "B: Port an (Tastatur/Maus an B nutzbar)");
        CHECK(!b.st.mod_en, "B: keine Rückspeisung");
        CHECK(power_output_available(0, 1, b.in.mounted, power_peer_alive(&b.in), b.in.peer_mounted), "B: Ausgang A verfügbar");
        CHECK(!power_output_available(1, 0, a.in.mounted, power_peer_alive(&a.in), a.in.peer_mounted), "A: Ausgang B gesperrt (PC B fehlt)");
        /* 2: PC B kommt dazu -> A schaltet Wandler ab, B speist A nicht */
        b.in.own_pc = true; b.in.sys_mv = 5000;
        run(&a, &b, true, true, 6000, 6400);
        b.in.mounted = true;
        run(&a, &b, true, true, 6400, 9000);
        CHECK(!a.st.mod_en, "A: Wandler aus, B hat eigenen PC");
        CHECK(!b.st.mod_en, "B: Wandler aus, A hat eigenen PC");
        CHECK(power_output_available(1, 0, a.in.mounted, power_peer_alive(&a.in), a.in.peer_mounted), "A: Ausgang B jetzt verfügbar");
        /* 3: PC A wird abgezogen; A läuft (Annahme) über AUX weiter, B muss speisen */
        a.in.own_pc = false; a.in.mounted = false; a.in.sys_mv = 4600;
        run(&a, &b, true, true, 9000, 9100);
        CHECK(!a.st.mod_en, "A: ohne eigenen PC nie Wandler an");
        run(&a, &b, true, true, 9100, 12000);
        CHECK(b.st.mod_en, "B: speist A, nachdem A keinen PC mehr meldet");
        CHECK(!power_output_available(0, 1, b.in.mounted, power_peer_alive(&b.in), b.in.peer_mounted), "B: Ausgang A gesperrt");
    }
    /* 4: Unterspannung am Port -> Abschaltung nach 100 ms, Wiederversuch nach 2 s */
    {
        side_t a = {0}, b = {0};
        a.in.own_pc = true; a.in.mounted = true; a.in.sys_mv = 5000;
        run(&a, &b, true, false, 0, 1000);
        CHECK(a.st.port_en, "Port an");
        a.in.sys_mv = 4000;
        run(&a, &b, true, false, 1000, 1090);
        CHECK(a.st.port_en, "Port bleibt bei kurzem Einbruch an");
        run(&a, &b, true, false, 1090, 1200);
        CHECK(!a.st.port_en, "Port nach 100 ms Unterspannung aus");
        CHECK(!a.st.mod_en, "Wandler bei Unterspannung aus");
        a.in.sys_mv = 5000;
        run(&a, &b, true, false, 1200, 2500);
        CHECK(!a.st.port_en, "Sperrzeit läuft noch");
        run(&a, &b, true, false, 2500, 3300);
        CHECK(a.st.port_en, "Wiederversuch nach Sperrzeit");
    }
    /* 5: Überspannung -> sofort aus */
    {
        side_t a = {0}, b = {0};
        a.in.own_pc = false; a.in.sys_mv = 5000;
        run(&a, &b, true, false, 0, 200);
        CHECK(a.st.port_en, "Port an (Versorgung über AUX)");
        a.in.sys_mv = 5800;
        run(&a, &b, true, false, 200, 220);
        CHECK(!a.st.port_en, "Port bei Überspannung sofort aus");
    }
    /* 6: eigener PC, aber nie enumeriert (Ladegerät/PC aus) -> Port nach 3 s aus, kein Wandler */
    {
        side_t a = {0}, b = {0};
        a.in.own_pc = true; a.in.sys_mv = 5000;
        run(&a, &b, true, false, 0, 2900);
        CHECK(a.st.port_en, "Port in Startphase an");
        run(&a, &b, true, false, 2900, 3100);
        CHECK(!a.st.port_en, "Port ohne Enumeration aus");
        CHECK(!a.st.mod_en, "kein Wandler ohne Enumeration");
    }
    /* 7: kein Ausgang verfügbar -> Umschaltung nicht blockiert */
    CHECK(power_output_available(1, 0, false, false, false), "keiner verfügbar: nicht blockieren");
    /* 8: Zeitüberlauf von now_ms (uint32) */
    {
        side_t a = {0};
        a.in.own_pc = true; a.in.mounted = true; a.in.sys_mv = 5000;
        uint32_t t0 = 0xFFFFF000u;
        for (uint32_t k = 0; k < 400; k++) tick(&a, t0 + k * 10);
        CHECK(a.st.mod_en, "Wandler an trotz Zählerüberlauf");
        CHECK(a.st.port_en, "Port an trotz Zählerüberlauf");
    }
    printf("%d Prüfungen, %d Fehler\n", checks, fails);
    return fails ? 1 : 0;
}
