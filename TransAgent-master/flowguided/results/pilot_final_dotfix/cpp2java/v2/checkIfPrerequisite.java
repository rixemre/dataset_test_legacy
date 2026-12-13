import java.util.*;
    static List<Boolean> checkIfPrerequisite(int numCourses, int[][] prerequisites, int[][] queries) {
        
        List<List<Integer>> g = new ArrayList<>();
        int[] indgree = new int[numCourses];
        boolean[][] isPre = new boolean[numCourses][numCourses];
        for (int i = 0; i < numCourses; i++) {
            g.add(new ArrayList<>());
        }

        
        for (int[] p : prerequisites) {
            ++indgree[p[1]];
            g.get(p[0]).add(p[1]);
        }

        
        Queue<Integer> q = new LinkedList<>();
        for (int i = 0; i < numCourses; i++) {
            if (indgree[i] == 0) {
                q.offer(i);
            }
        }

        
        while (!q.isEmpty()) {
            int cur = q.poll();
            for (int ne : g.get(cur)) {
                isPre[cur][ne] = true;
                for (int i = 0; i < numCourses; i++) {
                    isPre[i][ne] = isPre[i][ne] || isPre[i][cur];
                }
                --indgree[ne];
                if (indgree[ne] == 0) {
                    q.offer(ne);
                }
            }
        }

        
        List<Boolean> res = new ArrayList<>();
        for (int[] query : queries) {
            res.add(isPre[query[0]][query[1]]);
        }
        return res;
    }
