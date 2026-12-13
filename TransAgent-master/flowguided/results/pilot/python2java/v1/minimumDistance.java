import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
    static int minimumDistance(ArrayList<ArrayList<Integer>> points) {
        ArrayList<Integer> sx = new ArrayList<>();
        ArrayList<Integer> sy = new ArrayList<>();
        for (ArrayList<Integer> p : points) {
            sx.add(p.get(0) - p.get(1));
            sy.add(p.get(0) + p.get(1));
        }
        Collections.sort(sx);
        Collections.sort(sy);
        
        int res = Integer.MAX_VALUE;
        for (ArrayList<Integer> p : points) {
            sx.remove(Integer.valueOf(p.get(0) - p.get(1)));
            sy.remove(Integer.valueOf(p.get(0) + p.get(1)));
            
            res = Math.min(res, Math.max(sx.get(sx.size() - 1) - sx.get(0), sy.get(sy.size() - 1) - sy.get(0)));
            sx.add(p.get(0) - p.get(1));
            sy.add(p.get(0) + p.get(1));
            Collections.sort(sx);
            Collections.sort(sy);
        }
        
        return res;
    }
