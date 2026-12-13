import java.util.*;
    static List<Boolean> checkIfPrerequisite(int numCourses, List<List<Integer>> prerequisites, List<List<Integer>> queries) {
        List<List<Integer>> g = new ArrayList<>(Collections.nCopies(numCourses, new ArrayList<>()));
        int[] indgree = new int[numCourses];
        boolean[][] isPre = new boolean[numCourses][numCourses];
        for (List<Integer> p : prerequisites) {
            ++indgree[p.get(1)];
            g.get(p.get(0)).add(p.get(1));
        }
        Queue<Integer> q = new LinkedList<>();
        for (int i = 0; i < numCourses; ++i) {
            if (indgree[i] == 0) {
                q.offer(i);
            }
        }
        while (!q.isEmpty()) {
            int cur = q.poll();
            for (int ne : g.get(cur)) {
                isPre[cur][ne] = true;
                for (int i = 0; i < numCourses; ++i) {
                    isPre[i][ne] = isPre[i][ne] || isPre[i][cur];
                }
                --indgree[ne];
                if (indgree[ne] == 0) {
                    q.offer(ne);
                }
            }
        }
        List<Boolean> res = new ArrayList<>();
        for (List<Integer> query : queries) {
            res.add(isPre[query.get(0)][query.get(1)]);
        }
        return res;
    }
