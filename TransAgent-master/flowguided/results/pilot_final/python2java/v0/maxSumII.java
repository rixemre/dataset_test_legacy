import java.util.*;
    static int[] maxSumII(int n, int[] arr, int[] brr) {
        int[] ans = new int[n];
        int ma = 0;
        int[] v = new int[n];
        int[][] vp = new int[n][2];
        ArrayList<Integer> fans = new ArrayList<>();
        for (int i : brr) {
            fans.add(ma);
            int b = i - 1;
            int temp = arr[b];
            int left = b;
            int right = b;
            if (b - 1 >= 0 && v[b - 1] != 0) {
                temp += ans[b - 1];
                left = Math.min(left, vp[b - 1][0]);
            }
            if (b + 1 < n && v[b + 1] != 0) {
                temp += ans[b + 1];
                right = Math.max(right, vp[b + 1][1]);
            }
            v[b] = arr[b];
            ans[left] = temp;
            ans[right] = temp;
            vp[left][0] = left;
            vp[left][1] = right;
            vp[right][0] = left;
            vp[right][1] = right;
            ma = Math.max(temp, ma);
        }
        Collections.reverse(fans);
        return fans.stream().mapToInt(i -> i).toArray();
    }
