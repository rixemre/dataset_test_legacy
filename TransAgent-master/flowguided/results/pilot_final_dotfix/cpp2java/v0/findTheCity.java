import java.util.*;
    static int findTheCity(int n, int[][] edges, int distanceThreshold) {
        int[][] mp = new int[n][n];
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < n; j++) {
                if (i != j) {
                    mp[i][j] = Integer.MAX_VALUE / 2;
                }
            }
        }
        for (int[] edge : edges) {
            int from = edge[0], to = edge[1], weight = edge[2];
            mp[from][to] = mp[to][from] = weight;
        }
        for (int k = 0; k < n; k++) {
            for (int i = 0; i < n; i++) {
                for (int j = 0; j < n; j++) {
                    mp[i][j] = Math.min(mp[i][j], mp[i][k] + mp[k][j]);
                }
            }
        }
        int minNeighbors = Integer.MAX_VALUE;
        int city = -1;
        for (int i = 0; i < n; i++) {
            int count = 0;
            for (int j = 0; j < n; j++) {
                if (mp[i][j] <= distanceThreshold) {
                    count++;
                }
            }
            if (count <= minNeighbors) {
                minNeighbors = count;
                city = i;
            }
        }
        return city;
    }
