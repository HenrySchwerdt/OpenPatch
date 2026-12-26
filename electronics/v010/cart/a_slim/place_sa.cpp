// Annealing search for the slim cart A placement (TEST PROJECT, water only).  c++ -O2 -std=c++17 place_sa.cpp -o place_sa
// usage: place_sa problem.txt seed seconds  -> placement table on stdout, cost on stderr. problem.txt comes from place_cart_a.py --dump.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <random>
#include <string>
#include <vector>
using namespace std;
struct Box { double x0, y0, x1, y1; };
struct Part { string ref; double x, y; int rot, side; bool free, flip; Box crt; vector<int> nets, by; };
struct Pin { int part; double x, y; };
struct Net { string name; double w; vector<Pin> pins; bool hasU1; };
struct By { Pin a, b; double w; };
static vector<Part> P; static vector<Net> N; static vector<By> B; static vector<Box> Z[2]; static double lam = 4, GAP = 0.2; static int U1 = -1;
static void xf(double x, double y, int rot, int side, double &a, double &b) {        // place_cup.xf
  if (side) x = -x;
  if (rot == 0) { a = x; b = y; } else if (rot == 90) { a = y; b = -x; } else if (rot == 180) { a = -x; b = -y; } else { a = -y; b = x; }
}
static Box boxOf(const Part &p) {
  double a, b, c, d; xf(p.crt.x0, p.crt.y0, p.rot, p.side, a, b); xf(p.crt.x1, p.crt.y1, p.rot, p.side, c, d);
  return {p.x + min(a, c), p.y + min(b, d), p.x + max(a, c), p.y + max(b, d)};
}
static double ov(const Box &a, const Box &c, double m) {
  double w = min(a.x1, c.x1) - max(a.x0, c.x0) + m, h = min(a.y1, c.y1) - max(a.y0, c.y0) + m;
  return (w > 1e-6 && h > 1e-6) ? min(w, h) + 0.2 * w * h + 0.15 : 0.0;
}
static void pos(const Pin &q, double &x, double &y) { const Part &p = P[q.part]; xf(q.x, q.y, p.rot, p.side, x, y); x += p.x; y += p.y; }
static double netCost(const Net &n) {
  double x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; bool s[2] = {false, false};
  for (auto &q : n.pins) { double x, y; pos(q, x, y); x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y); if (q.part != U1) s[P[q.part].side] = true; }
  return n.w * (x1 - x0 + y1 - y0 + (s[0] && s[1] ? 0.6 : 0.0));
}
static double byCost(const By &q) {
  double a, b, c, d; pos(q.a, a, b); pos(q.b, c, d);
  return q.w * (fabs(a - c) + fabs(b - d)) + (P[q.a.part].side != P[q.b.part].side ? 3.0 : 0.0);
}
static double pen(int i, const vector<Box> &bx) {
  double c = 0; const Box &b = bx[i];
  for (auto &z : Z[P[i].side]) c += ov(b, z, 0);
  for (size_t j = 0; j < P.size(); j++) if ((int)j != i && P[j].side == P[i].side) c += ov(b, bx[j], GAP);
  return c;
}
int main(int argc, char **argv) {
  ifstream f(argv[1]); mt19937 R(atoi(argv[2])); double sec = atof(argv[3]); string k;
  uniform_real_distribution<double> U(0, 1);
  while (f >> k) {
    if (k == "PART") { Part p; int fr, fl; f >> p.ref >> p.x >> p.y >> p.rot >> p.side >> fr >> fl >> p.crt.x0 >> p.crt.y0 >> p.crt.x1 >> p.crt.y1; p.free = fr; p.flip = fl; if (p.ref == "U1") U1 = P.size(); P.push_back(p); }
    else if (k == "NET") { Net n; int c; f >> n.name >> n.w >> c; while (c--) { Pin q; f >> q.part >> q.x >> q.y; n.pins.push_back(q); } N.push_back(n); }
    else if (k == "BY") { By q; f >> q.a.part >> q.a.x >> q.a.y >> q.b.part >> q.b.x >> q.b.y >> q.w; B.push_back(q); }
    else if (k == "BLOCK") { int s; Box b; f >> s >> b.x0 >> b.y0 >> b.x1 >> b.y1; Z[s].push_back(b); }
  }
  for (size_t i = 0; i < N.size(); i++) for (auto &q : N[i].pins) if (P[q.part].nets.empty() || P[q.part].nets.back() != (int)i) P[q.part].nets.push_back(i);
  for (size_t i = 0; i < B.size(); i++) { P[B[i].a.part].by.push_back(i); P[B[i].b.part].by.push_back(i); }
  vector<int> fr; for (size_t i = 0; i < P.size(); i++) if (P[i].free) fr.push_back(i);
  vector<Box> bx; for (auto &p : P) bx.push_back(boxOf(p));
  auto local = [&](const vector<int> &v) {
    double c = 0; static vector<int> n; n.clear();
    for (int i : v) { c += lam * pen(i, bx); for (int q : P[i].by) c += byCost(B[q]); for (int q : P[i].nets) n.push_back(q); }
    sort(n.begin(), n.end()); n.erase(unique(n.begin(), n.end()), n.end());
    for (int q : n) c += netCost(N[q]);
    return c; };
  auto t0 = chrono::steady_clock::now(); double T = 20, fr_ = 0; long it = 0; vector<int> v;
  int rots[4] = {0, 90, 180, 270};
  for (;; it++) {
    if (it % 512 == 0) { fr_ = chrono::duration<double>(chrono::steady_clock::now() - t0).count() / sec; if (fr_ >= 1) break; T = 20 * pow(0.02 / 20, fr_); lam = 3 + 80 * fr_ * fr_; }
    int i = fr[R() % fr.size()], j = -1; double u = U(R); Part a = P[i], b; v = {i};
    if (u > 0.86) { j = fr[R() % fr.size()]; if (j == i || (P[i].side != P[j].side && !(P[i].flip && P[j].flip))) continue; b = P[j]; v.push_back(j); }
    double c0 = local(v);
    if (u < 0.62) { double d = 0.1 + 10 * pow(1 - fr_, 2.5); P[i].x = round((a.x + (U(R) * 2 - 1) * d) * 20) / 20; P[i].y = round((a.y + (U(R) * 2 - 1) * d) * 20) / 20; }
    else if (u < 0.78) P[i].rot = rots[R() % 4];
    else if (u < 0.86) { if (!a.flip) continue; P[i].side = 1 - a.side; }
    else { P[i].x = b.x; P[i].y = b.y; P[i].side = b.side; P[j].x = a.x; P[j].y = a.y; P[j].side = a.side; }
    if (P[i].x < 0 || P[i].x > 32 || P[i].y < 0 || P[i].y > 22) { P[i] = a; if (j >= 0) P[j] = b; continue; }
    bx[i] = boxOf(P[i]); if (j >= 0) bx[j] = boxOf(P[j]);
    double c1 = local(v);
    if (c1 > c0 && U(R) >= exp((c0 - c1) / T)) { P[i] = a; bx[i] = boxOf(a); if (j >= 0) { P[j] = b; bx[j] = boxOf(b); } }
  }
  double c = 0, pp = 0; for (auto &n : N) c += netCost(n); for (auto &q : B) c += byCost(q); for (int i : fr) pp += pen(i, bx);
  fprintf(stderr, "seed %s moves %ld cost %.1f penalty %.2f\n", argv[2], it, c, pp);
  for (auto &p : P) printf("%s %.4f %.4f %d %s\n", p.ref.c_str(), p.x, p.y, p.rot, p.side ? "B" : "F");
}
