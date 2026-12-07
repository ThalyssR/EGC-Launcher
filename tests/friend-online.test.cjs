// Regression test of the real function in this checkout's web/app.js.
// Keep this file in the repository: the existing EXE workflow calls it.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const code = fs.readFileSync(path.join(__dirname, '../web/app.js'), 'utf8');
const start = code.indexOf('function returningFriends(');
const end = code.indexOf('function friendNotice(', start);
assert.ok(start >= 0 && end > start, 'Cannot find returningFriends in web/app.js');
const returningFriends = vm.runInNewContext(code.slice(start,end) + '\nreturningFriends;');
const snap = (friends, id='self') => ({id, now:100, friends});
const f = (id,seen,accepted=true) => ({id,seen,accepted});
const ids = (previous,current) => Array.from(returningFriends(previous,current), x => x.id);
assert.deepEqual(ids(null,snap([f('a',99)])), []);
assert.deepEqual(ids(snap([f('a',60)]),snap([f('a',99)])), ['a']);
assert.deepEqual(ids(snap([f('a',99)]),snap([f('a',99)])), []);
assert.deepEqual(ids(snap([f('a',60)]),snap([f('a',60)])), []);
assert.deepEqual(ids(snap([f('a',60)]),snap([f('a',99,false)])), []);
assert.deepEqual(ids(snap([f('a',60,false)]),snap([f('a',99)])), []);
assert.deepEqual(ids(snap([f('a',60)]),snap([f('a',99)],'other')), []);
assert.deepEqual(ids(snap([]),snap([f('a',99)])), []);
console.log('8 friend presence checks passed');
