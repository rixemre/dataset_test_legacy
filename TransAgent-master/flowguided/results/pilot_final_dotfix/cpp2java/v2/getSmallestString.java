import java.lang.Math;
    static String getSmallestString(String s, int k) {
        for (int i = 0; i < s.length(); i++) {
            
            int dis = Math.min(s.charAt(i) - 'a', 'z' - s.charAt(i) + 1);
            
            if (dis > k) {
                
                s = s.substring(0, i) + (char)(s.charAt(i) - k) + s.substring(i + 1);
                break;
            } else {
                
                s = s.substring(0, i) + 'a' + s.substring(i + 1);
                k -= dis;
            }
        }
        
        return s;
    }
