import java.util.PriorityQueue;
import java.util.Collections;
import java.lang.Math;
    public static int pickGifts(int[] gifts, int k) {
        PriorityQueue<Integer> q = new PriorityQueue<>(Collections.reverseOrder());
        for (int gift : gifts) {
            q.offer(-gift);
        }
        while (k > 0) {
            int x = q.poll();
            q.offer(Math.max(x, -(int)Math.sqrt(-x)));
            k -= 1;
        }
        int sum = 0;
        while (!q.isEmpty()) {
            sum += q.poll();
        }
        return -sum;
    }
