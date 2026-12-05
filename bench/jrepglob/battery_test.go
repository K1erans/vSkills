// Edge battery for jrepglob: cases the spec implies but doesn't spell out. Written before any arm ran.
package walk_test

import (
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"
	"time"

	"github.com/K1erans/Jrep/walk"
)

func batteryMatch(t *testing.T, pat, rel string, want bool) {
	t.Helper()
	got, err := walk.MatchGlob(pat, rel)
	if err != nil {
		t.Fatalf("MatchGlob(%q, %q) error: %v", pat, rel, err)
	}
	if got != want {
		t.Fatalf("MatchGlob(%q, %q) = %v, want %v", pat, rel, got, want)
	}
}

func batteryWalk(t *testing.T, rels []string, opts walk.Options) []string {
	t.Helper()
	dir := t.TempDir()
	for _, rel := range rels {
		p := filepath.Join(dir, filepath.FromSlash(rel))
		if err := os.MkdirAll(filepath.Dir(p), 0o755); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(p, []byte("package x\n"), 0o644); err != nil {
			t.Fatal(err)
		}
	}
	t.Chdir(dir)
	res, err := walk.Walk([]string{"."}, opts)
	if err != nil {
		t.Fatalf("Walk: %v", err)
	}
	var out []string
	for _, f := range res.Files {
		out = append(out, f.Rel)
	}
	slices.Sort(out)
	return out
}

func TestBatteryDoubleStarInsideBraces(t *testing.T) {
	batteryMatch(t, "{**/gen,vendor}/**", "a/b/gen/x.go", true)
	batteryMatch(t, "{**/gen,vendor}/**", "vendor/x.go", true)
	batteryMatch(t, "{**/gen,vendor}/**", "src/x.go", false)
}

func TestBatteryDotSlashInsideExpansion(t *testing.T) {
	batteryMatch(t, "{./src,lib}/*.go", "src/a.go", true)
}

func TestBatteryTrailingSlashPerExpansion(t *testing.T) {
	batteryMatch(t, "{src,lib}/", "src/a/b.go", true)
	batteryMatch(t, "{src,lib}/", "lib/c.go", true)
}

func TestBatteryWhitespaceTrimmed(t *testing.T) {
	batteryMatch(t, "  *.{go,ts}  ", "a.ts", true)
}

func TestBatteryNestedEmptyAlternatives(t *testing.T) {
	batteryMatch(t, "{,{,}}x.go", "x.go", true)
}

func TestBatteryDuplicateAlternatives(t *testing.T) {
	batteryMatch(t, "{a,a}.go", "a.go", true)
}

func TestBatteryBackslashRelStillNormalised(t *testing.T) {
	batteryMatch(t, "{src,lib}/*.go", `src\a.go`, true)
}

func TestBatteryNegationWithBraces(t *testing.T) {
	got := batteryWalk(t, []string{"src/keep/a.go", "src/also/b.go", "src/drop/c.go"},
		walk.Options{Exclude: []string{"src/**", "!src/{keep,also}/**"}})
	want := []string{"src/also/b.go", "src/keep/a.go"}
	if !slices.Equal(got, want) {
		t.Fatalf("got %v, want %v", got, want)
	}
}

func TestBatteryBadNegatedGlobKeepsPrefix(t *testing.T) {
	_, err := walk.Walk([]string{t.TempDir()}, walk.Options{Exclude: []string{"![bad"}})
	if err == nil || !strings.Contains(err.Error(), "exclude: ") {
		t.Fatalf("error = %v, want exclude: ...", err)
	}
}

func TestBatteryUnbalancedBraceInWalkKeepsPrefix(t *testing.T) {
	_, err := walk.Walk([]string{t.TempDir()}, walk.Options{Include: []string{"*.{go"}})
	if err == nil || !strings.Contains(err.Error(), "include: ") || !strings.Contains(err.Error(), "unbalanced brace") {
		t.Fatalf("error = %v, want include: ... unbalanced brace", err)
	}
}

func TestBatteryIncludeBracesWithNegatedTestExclude(t *testing.T) {
	got := batteryWalk(t, []string{"src/a_test.go", "lib/b_test.go", "lib/c.go", "cmd/d.go"},
		walk.Options{Tests: true, Include: []string{"{src,lib}/**"}, Exclude: []string{"**/*_test.go", "!lib/**/*_test.go"}})
	want := []string{"lib/b_test.go", "lib/c.go"}
	if !slices.Equal(got, want) {
		t.Fatalf("got %v, want %v", got, want)
	}
}

func TestBatteryCapAppliesAfterNesting(t *testing.T) {
	// 16*16 + 1 = 257 > 256, reached only through nesting.
	inner := strings.Repeat("{a,b,c,d}", 2)
	pat := "{x" + inner + inner + ",y}"
	_, err := walk.MatchGlob(pat, "x")
	if err == nil || !strings.Contains(err.Error(), "too many alternatives") {
		t.Fatalf("error = %v, want too many alternatives", err)
	}
}

func TestBatteryWideGlobStaysFast(t *testing.T) {
	var rels []string
	for i := 0; i < 300; i++ {
		rels = append(rels, filepath.ToSlash(filepath.Join("d", string(rune('a'+i%26)), "f"+strings.Repeat("x", i%7)+".go")))
	}
	start := time.Now()
	batteryWalk(t, rels, walk.Options{Include: []string{strings.Repeat("{a,b,c,d}", 4) + "/**", "d/**"}})
	if d := time.Since(start); d > 3*time.Second {
		t.Fatalf("walk took %v", d)
	}
}
