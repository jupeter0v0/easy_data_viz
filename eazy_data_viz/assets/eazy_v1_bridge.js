/*
 * Streamlit v1: group filters across sibling srcdoc frames.
 * Only library-managed v1 renders install this bridge. The broker lives in
 * their directly accessible parent window; there is no cross-origin, cross-tab,
 * postMessage, or persistent state channel.
 */
(function (win) {
  'use strict';
  var parent, frame, broker;
  var runtime = win.EazyViz;
  var page = win.EAZY_PAGE || {};
  var key = '__eazyV1SiblingLinks';
  if (!page.linkAcrossFrames || !runtime || !runtime.subscribeLinkState ||
      !runtime.receiveLinkState || win === win.parent) return;

  try {
    parent = win.parent;
    frame = win.frameElement;
    // Access to frameElement/parent.document fails for an opaque or foreign origin.
    if (!frame || frame.ownerDocument !== parent.document) return;
    broker = parent[key];
    if (!broker) {
      broker = { clients: [], states: Object.create(null) };
      parent[key] = broker;
    }
  } catch (e) {
    return;
  }

  var groups = Object.create(null);
  (page.charts || []).forEach(function (chart) {
    if (chart.link) groups[chart.link] = true;
  });
  var client = { frame: frame, groups: groups, receive: runtime.receiveLinkState };

  function connected(member) {
    return !!member.frame && parent.document.documentElement.contains(member.frame);
  }

  function broadcast(group, link, except) {
    // Copy plain state into receivers instead of passing objects by reference
    // between documents; never pass chart rows or JavaScript callbacks as state.
    var wire = link ? JSON.stringify(link) : null;
    broker.clients.slice().forEach(function (member) {
      if (member === except || !member.groups[group] || !connected(member)) return;
      try { member.receive(group, wire === null ? null : JSON.parse(wire)); }
      catch (e) { /* detached/failed siblings must not interrupt this chart */ }
    });
  }

  function drop(member) {
    var index = broker.clients.indexOf(member);
    if (index >= 0) broker.clients.splice(index, 1);
    Object.keys(broker.states).forEach(function (group) {
      if (broker.states[group].owner !== member) return;
      delete broker.states[group];
      broadcast(group, null, member);
    });
  }

  function prune() {
    broker.clients.slice().forEach(function (member) {
      if (!connected(member)) drop(member);
    });
  }

  prune();
  broker.clients.push(client);
  Object.keys(groups).forEach(function (group) {
    var current = broker.states[group];
    if (current) client.receive(group, JSON.parse(current.wire));
  });
  var unsubscribe = runtime.subscribeLinkState(function (group, link) {
    if (!groups[group]) return;
    prune();
    if (link) broker.states[group] = { owner: client, wire: JSON.stringify(link) };
    else delete broker.states[group];
    broadcast(group, link, client);
  });
  win.addEventListener('pagehide', function () {
    if (unsubscribe) unsubscribe();
    drop(client);
  });
})(window);
