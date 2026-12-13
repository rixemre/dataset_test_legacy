import java.util.PriorityQueue;
import java.lang.Math;
    public static int pickGifts(int[] gifts, int k) {
        PriorityQueue<Integer> q = new PriorityQueue<>((a, b) -> b - a);
        for (int gift : gifts) {
            q.offer(-gift);
        }
        while (k > 0) {
            int x = q.poll();
            q.offer(Math.max(x, -(int)Math.sqrt(-x)));
            k--;
        }
        int sum = 0;
        while (!q.isEmpty()) {
            sum += q.poll();
        }
        return -sum;
    }
