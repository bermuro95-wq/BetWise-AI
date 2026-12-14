import { useEffect, useState } from "react";
import { View, Text, FlatList, StyleSheet, ActivityIndicator, RefreshControl } from "react-native";
import { fetchMatches, fetchHealth } from "@/lib/api";

export default function HomeScreen() {
  const [matches, setMatches] = useState<any[]>([]);
  const [health, setHealth] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    setLoading(true);
    setError(null);
    try {
      const [h, m] = await Promise.all([fetchHealth(), fetchMatches(1, 15)]);
      setHealth(h);
      setMatches(m.items || []);
    } catch (e: any) {
      setError(e.message || "Cannot reach API. Use your machine IP if testing on device.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  if (loading && !matches.length) {
    return (
      <View style={styles.center}>
        <ActivityIndicator color="#33a1ff" size="large" />
        <Text style={styles.muted}>Loading matches…</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      {health && (
        <View style={styles.banner}>
          <Text style={styles.bannerText}>
            {health.matches_loaded?.toLocaleString()} matches · {health.data_date_range}
          </Text>
        </View>
      )}
      {error && (
        <View style={styles.error}>
          <Text style={styles.errorText}>{error}</Text>
        </View>
      )}
      <FlatList
        data={matches}
        keyExtractor={(item) => item.match_id}
        refreshControl={<RefreshControl refreshing={loading} onRefresh={load} tintColor="#33a1ff" />}
        renderItem={({ item }) => (
          <View style={styles.card}>
            <Text style={styles.meta}>
              {item.competition_name} · {item.match_date}
            </Text>
            <Text style={styles.team}>{item.home_team}</Text>
            <Text style={styles.score}>
              {item.home_score_ft != null ? `${item.home_score_ft} – ${item.away_score_ft}` : "vs"}
            </Text>
            <Text style={styles.team}>{item.away_team}</Text>
          </View>
        )}
        ListEmptyComponent={<Text style={styles.muted}>No matches</Text>}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#0b1220" },
  center: { flex: 1, justifyContent: "center", alignItems: "center", backgroundColor: "#0b1220" },
  banner: { padding: 12, backgroundColor: "#111827", borderBottomWidth: 1, borderBottomColor: "#1f2937" },
  bannerText: { color: "#9ca3af", fontSize: 12, textAlign: "center" },
  error: { margin: 12, padding: 12, backgroundColor: "#451a03", borderRadius: 8 },
  errorText: { color: "#fcd34d", fontSize: 13 },
  card: {
    marginHorizontal: 12,
    marginVertical: 6,
    padding: 14,
    backgroundColor: "#111827",
    borderRadius: 12,
    borderWidth: 1,
    borderColor: "#1f2937",
  },
  meta: { color: "#6b7280", fontSize: 11, marginBottom: 6 },
  team: { color: "#f3f4f6", fontSize: 15, fontWeight: "600" },
  score: { color: "#33a1ff", fontSize: 18, fontWeight: "700", marginVertical: 4 },
  muted: { color: "#6b7280", marginTop: 8 },
});
