import java.lang.StringBuilder;
    static String smallestString(int n, String s) {
        StringBuilder answer = new StringBuilder(s);
        int odd = n % 2;
        
        if (n == 1) {
            return "-1";
        }
        
        for (int i = 0; i < (n / 2); i++) {
            
            if (s.charAt(i) != 'a') {
                
                answer.setCharAt(i, 'a');
                return answer.toString();
            }
        }
        
        answer.setCharAt(answer.length() - 1, 'b');
        return answer.toString();
    }
