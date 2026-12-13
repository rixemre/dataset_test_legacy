import java.util.List;
    public static boolean carPooling(List<List<Integer>> trips, int capacity) {
        int to_max = 0;
        for (List<Integer> trip : trips) {
            to_max = Math.max(to_max, trip.get(2));
        }
        int[] diff = new int[to_max + 1];
        for (List<Integer> trip : trips) {
            int num_i = trip.get(0);
            int from_i = trip.get(1);
            int to_i = trip.get(2);
            diff[from_i] += num_i;
            diff[to_i] -= num_i;
        }
        int count = 0;
        for (int i = 0; i <= to_max; i++) {
            count += diff[i];
            if (count > capacity) {
                return false;
            }
        }
        return true;
    }
