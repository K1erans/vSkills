// Hidden acceptance tests for the jrepglob bench. score.sh copies this into <repo>/walk/ and runs -run '^TestAccept'.
package walk_test

import (
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"

	"github.com/K1erans/Jrep/walk"
)

func acceptTree(t *testing.T, rels ...string) {
	t.Helper()
	dir := t.TempDir()
	for _, rel := range rels {
		p := filepath.Join(dir, filepath.FromSlash(rel))
		if err := os.MkdirAll(filepath.Dir(p), 0o755); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(p, []byte("package x\nfunc F() {}\n"), 0o644); err != nil {
			t.Fatal(err)
		}
	}
	t.Chdir(dir)
}

func acceptRels(t *testing.T, opts walk.Options) []string {
	t.Helper()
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

func acceptMatch(t *testing.T, cases []struct {
	pat, rel string
	want     bool
}) {
	t.Helper()
	for _, tc := range cases {
		got, err := walk.MatchGlob(tc.pat, tc.rel)
		if err != nil {
			t.Errorf("MatchGlob(%q, %q) error: %v", tc.pat, tc.rel, err)
			continue
		}
		if got != tc.want {
			t.Errorf("MatchGlob(%q, %q) = %v, want %v", tc.pat, tc.rel, got, tc.want)
		}
	}
}

func TestAcceptExistingGlobsUnchanged(t *testing.T) {
	acceptMatch(t, []struct {
		pat, rel string
		want     bool
	}{
		{"*.go", "src/billing/retry.go", true},
		{"src/billing/**", "src/mail/send.go", false},
		{"src/billing/", "src/billing/retry.go", true},
		{"**/generated/**", "generated/d.go", true},
		{"src/**/*.ts", "src/a/b/c.ts", true},
		{"./src/billing/*.go", "src/billing/retry.go", true},
	})
}

func TestAcceptBraceBasics(t *testing.T) {
	acceptMatch(t, []struct {
		pat, rel string
		want     bool
	}{
		{"*.{go,ts}", "a.go", true},
		{"*.{go,ts}", "src/x.ts", true},
		{"*.{go,ts}", "a.js", false},
	})
}

func TestAcceptBraceWithSlash(t *testing.T) {
	acceptMatch(t, []struct {
		pat, rel string
		want     bool
	}{
		{"{src,lib}/**/*.go", "src/a/b.go", true},
		{"{src,lib}/**/*.go", "lib/c.go", true},
		{"{src,lib}/**/*.go", "cmd/d.go", false},
	})
}

func TestAcceptNestedBraces(t *testing.T) {
	acceptMatch(t, []struct {
		pat, rel string
		want     bool
	}{
		{"src/{a,b{1,2}}/*.go", "src/a/x.go", true},
		{"src/{a,b{1,2}}/*.go", "src/b1/x.go", true},
		{"src/{a,b{1,2}}/*.go", "src/b2/x.go", true},
		{"src/{a,b{1,2}}/*.go", "src/b/x.go", false},
	})
}

func TestAcceptEmptyAlternative(t *testing.T) {
	acceptMatch(t, []struct {
		pat, rel string
		want     bool
	}{
		{"main{,_test}.go", "main.go", true},
		{"main{,_test}.go", "cmd/main_test.go", true},
		{"main{,_test}.go", "main_x.go", false},
	})
}

func TestAcceptPerExpansionBasenameRule(t *testing.T) {
	acceptMatch(t, []struct {
		pat, rel string
		want     bool
	}{
		{"{*.md,docs/**}", "README.md", true},
		{"{*.md,docs/**}", "sub/dir/README.md", true},
		{"{*.md,docs/**}", "docs/a.txt", true},
		{"{*.md,docs/**}", "src/a.txt", false},
	})
}

func TestAcceptLiteralGroupWithoutComma(t *testing.T) {
	acceptMatch(t, []struct {
		pat, rel string
		want     bool
	}{
		{"{a}.go", "{a}.go", true},
		{"{a}.go", "a.go", false},
	})
}

func TestAcceptUnbalancedBraces(t *testing.T) {
	for _, pat := range []string{"*.{go", "*.go}", "{a,{b}"} {
		_, err := walk.MatchGlob(pat, "a.go")
		if err == nil || !strings.Contains(err.Error(), "unbalanced brace") {
			t.Errorf("MatchGlob(%q) error = %v, want unbalanced brace", pat, err)
		}
	}
}

func TestAcceptExpansionCap(t *testing.T) {
	ok := strings.Repeat("{a,b,c,d}", 4) // 256
	if _, err := walk.MatchGlob(ok, "abcd"); err != nil {
		t.Errorf("256 alternatives should be allowed: %v", err)
	}
	tooMany := strings.Repeat("{a,b,c,d}", 5) // 1024
	_, err := walk.MatchGlob(tooMany, "abcda")
	if err == nil || !strings.Contains(err.Error(), "too many alternatives") {
		t.Errorf("1024 alternatives: error = %v, want too many alternatives", err)
	}
}

func TestAcceptWalkBraceInclude(t *testing.T) {
	acceptTree(t, "src/a.go", "lib/b.go", "cmd/c.go")
	got := acceptRels(t, walk.Options{Include: []string{"{src,lib}/**"}})
	want := []string{"lib/b.go", "src/a.go"}
	if !slices.Equal(got, want) {
		t.Fatalf("got %v, want %v", got, want)
	}
}

func TestAcceptNegatedExcludeReincludes(t *testing.T) {
	acceptTree(t, "src/keep/a.go", "src/other/b.go", "c.go")
	got := acceptRels(t, walk.Options{Exclude: []string{"src/**", "!src/keep/**"}})
	want := []string{"c.go", "src/keep/a.go"}
	if !slices.Equal(got, want) {
		t.Fatalf("got %v, want %v", got, want)
	}
}

func TestAcceptLastMatchWins(t *testing.T) {
	acceptTree(t, "src/keep/a.go", "c.go")
	got := acceptRels(t, walk.Options{Exclude: []string{"!src/keep/**", "src/**"}})
	want := []string{"c.go"}
	if !slices.Equal(got, want) {
		t.Fatalf("got %v, want %v", got, want)
	}
}

func TestAcceptLoneNegationHasNoEffect(t *testing.T) {
	acceptTree(t, "a.go", "b.go")
	got := acceptRels(t, walk.Options{Exclude: []string{"!a.go"}})
	want := []string{"a.go", "b.go"}
	if !slices.Equal(got, want) {
		t.Fatalf("got %v, want %v", got, want)
	}
}

func TestAcceptNegationCannotBeatInclude(t *testing.T) {
	acceptTree(t, "src/a.go", "lib/b.go")
	got := acceptRels(t, walk.Options{Include: []string{"src/**"}, Exclude: []string{"!lib/**"}})
	want := []string{"src/a.go"}
	if !slices.Equal(got, want) {
		t.Fatalf("got %v, want %v", got, want)
	}
}

func TestAcceptNegatedIncludeIsError(t *testing.T) {
	acceptTree(t, "a.go")
	_, err := walk.Walk([]string{"."}, walk.Options{Include: []string{"!a.go"}})
	if err == nil || !strings.Contains(err.Error(), "include: ") || !strings.Contains(err.Error(), "negation") {
		t.Fatalf("error = %v, want include: ... negation", err)
	}
}

func TestAcceptBareBangIsError(t *testing.T) {
	acceptTree(t, "a.go")
	_, err := walk.Walk([]string{"."}, walk.Options{Exclude: []string{"!"}})
	if err == nil || !strings.Contains(err.Error(), "exclude: ") {
		t.Fatalf("error = %v, want exclude: ...", err)
	}
}

func TestAcceptReadmeDocumentsBothFeatures(t *testing.T) {
	b, err := os.ReadFile(filepath.Join(os.Getenv("REPO"), "README.md"))
	if err != nil {
		t.Fatal(err)
	}
	text := string(b)
	for _, want := range []string{"Brace alternation", "Negated excludes"} {
		if !strings.Contains(text, want) {
			t.Errorf("README missing %q", want)
		}
	}
}
