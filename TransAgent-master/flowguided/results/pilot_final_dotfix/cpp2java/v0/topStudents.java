import java.util.*;
    static List<Integer> topStudents(List<String> positive_feedback, List<String> negative_feedback, List<String> report, List<Integer> student_id, int k) {
        Map<String, Integer> words = new HashMap<>();
        for (String word : positive_feedback) {
            words.put(word, 3);
        }
        for (String word : negative_feedback) {
            words.put(word, -1);
        }
        List<int[]> A = new ArrayList<>();
        for (int i = 0; i < report.size(); i++) {
            String[] parts = report.get(i).split(" ");
            int score = 0;
            for (String part : parts) {
                if (words.containsKey(part)) {
                    score += words.get(part);
                }
            }
            A.add(new int[]{-score, student_id.get(i)});
        }
        Collections.sort(A, (a, b) -> {
            if (a[0] != b[0]) {
                return Integer.compare(a[0], b[0]);
            }
            return Integer.compare(a[1], b[1]);
        });
        List<Integer> top_k = new ArrayList<>();
        for (int i = 0; i < Math.min(k, A.size()); i++) {
            top_k.add(A.get(i)[1]);
        }
        return top_k;
    }
